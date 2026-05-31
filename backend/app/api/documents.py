from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import Optional
from loguru import logger
import os
import uuid
import json
import ast
import shutil
from datetime import datetime

from app.core.database import get_db
from app.models import Document, Project, TestCase
from app.schemas import document as document_schema
from app.config import get_settings
from app.services.document_parser import DocumentParser
from app.services.llm_analyzer import LLMAnalyzer
from app.services.testcase_generator import TestCaseGenerator

router = APIRouter()
settings = get_settings()


def merge_analysis_results(results: list[dict]) -> dict:
    """
    合并多个分块分析结果
    
    Args:
        results: 分析结果列表
        
    Returns:
        合并后的分析结果
    """
    merged = {
        'features': [],
        'business_rules': [],
        'edge_cases': [],
        'exception_scenarios': [],
        'user_flows': [],
        'data_requirements': [],
        'integration_points': [],
        'ui_elements': [],
        'performance_requirements': []
    }
    
    # 去重合并列表字段
    for result in results:
        for key in merged.keys():
            if key in result and isinstance(result[key], list):
                # 添加不重复的项
                for item in result[key]:
                    if isinstance(item, dict):
                        # 对于字典类型，根据'name'或'description'去重
                        item_key = item.get('name') or item.get('description', '')
                        if not any(
                            m.get('name') == item_key or m.get('description') == item_key 
                            for m in merged[key] if isinstance(m, dict)
                        ):
                            merged[key].append(item)
                    elif isinstance(item, str):
                        # 对于字符串，直接去重
                        if item not in merged[key]:
                            merged[key].append(item)
    
    logger.info(f"分析结果合并完成: {len(results)} 个片段，合并后功能点 {len(merged['features'])} 个")
    return merged


@router.post("/upload/{project_id}", response_model=document_schema.DocumentUploadResponse)
async def upload_document(
    project_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """上传文档"""
    # 验证项目是否存在
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")
    
    # 验证文件类型
    file_ext = file.filename.split('.')[-1].lower()
    if file_ext not in settings.SUPPORTED_FORMATS:
        raise HTTPException(
            status_code=400,
            detail=f"不支持的文件类型。支持的类型: {', '.join(settings.SUPPORTED_FORMATS)}"
        )
    
    # 注意：已移除文件大小限制
    
    try:
        # 保存文件
        upload_dir = os.path.join(settings.UPLOAD_DIR, str(project_id))
        os.makedirs(upload_dir, exist_ok=True)
        
        unique_filename = f"{uuid.uuid4()}_{file.filename}"
        file_path = os.path.join(upload_dir, unique_filename)
        
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # 创建文档记录
        from app.models.document import DocumentStatus
        db_document = Document(
            project_id=project_id,
            filename=file.filename,
            file_path=file_path,
            file_type=file_ext,
            file_size=len(content),
            status=DocumentStatus.PENDING
        )
        db.add(db_document)
        db.commit()
        db.refresh(db_document)
        
        logger.info(f"文档上传成功: {file.filename}")
        return db_document
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"文档上传失败: {e}")
        raise HTTPException(status_code=500, detail=f"文档上传失败: {str(e)}")


@router.get("/project/{project_id}", response_model=list[document_schema.DocumentResponse])
def get_project_documents(
    project_id: int,
    db: Session = Depends(get_db)
):
    """获取项目下的所有文档"""
    # 验证项目是否存在
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")
    
    # 获取项目下的所有文档
    documents = db.query(Document).filter(
        Document.project_id == project_id
    ).order_by(Document.created_at.desc()).all()
    
    return documents


@router.get("/{document_id}", response_model=document_schema.DocumentResponse)
def get_document(
    document_id: int,
    db: Session = Depends(get_db)
):
    """获取文档信息"""
    document = db.query(Document).filter(
        Document.id == document_id
    ).first()
    
    if not document:
        raise HTTPException(status_code=404, detail="文档不存在")
    
    return document


@router.get("/{document_id}/status", response_model=document_schema.DocumentStatusResponse)
def get_document_status(
    document_id: int,
    db: Session = Depends(get_db)
):
    """获取文档处理状态"""
    document = db.query(Document).filter(
        Document.id == document_id
    ).first()
    
    if not document:
        raise HTTPException(status_code=404, detail="文档不存在")
    
    return document


@router.post("/{document_id}/analyze")
def analyze_document(
    document_id: int,
    db: Session = Depends(get_db)
):
    """分析文档(同步方式)"""
    from app.models.document import DocumentStatus
    document = db.query(Document).filter(
        Document.id == document_id
    ).first()
    
    if not document:
        raise HTTPException(status_code=404, detail="文档不存在")
    
    if document.status == DocumentStatus.PROCESSING:
        raise HTTPException(status_code=400, detail="文档正在处理中")
    
    try:
        # 更新状态为处理中
        document.status = DocumentStatus.PROCESSING
        db.commit()
        
        # 1. 解析文档
        logger.info(f"开始解析文档: {document.filename}")
        parsed_content = DocumentParser.parse_document(document.file_path, document.file_type)
        cleaned_content = DocumentParser.clean_content(parsed_content)
        document.parsed_content = cleaned_content
        
        # 加载图片元数据（Excel文件）
        sidecar_path = document.file_path + ".images.json"
        if os.path.exists(sidecar_path):
            with open(sidecar_path, 'r', encoding='utf-8') as f:
                document.images = f.read()
            logger.info(f"加载图片元数据: {sidecar_path}")
        
        # 保存解析结果（即使后续LLM分析失败，用户也能查看解析内容）
        db.commit()
        logger.info(f"文档解析完成，内容长度: {len(cleaned_content) if cleaned_content else 0}")
        
        # 收集图片路径列表
        image_paths = []
        if document.images:
            try:
                images_meta = json.loads(document.images)
                for sheet_name, img_list in images_meta.items():
                    for img_info in img_list:
                        if img_info.get('path') and os.path.exists(img_info['path']):
                            image_paths.append(img_info['path'])
                if image_paths:
                    logger.info(f"收集到 {len(image_paths)} 张图片用于多模态分析")
            except Exception as e:
                logger.warning(f"解析图片元数据失败: {e}")
        
        # 2. LLM分析（支持分块处理）
        logger.info("开始LLM分析")
        analyzer = LLMAnalyzer()
        
        # 判断是否需要分块（超过35000字符时分块处理）
        SPLIT_THRESHOLD = 35000
        if len(cleaned_content) > SPLIT_THRESHOLD:
            logger.info(f"文档内容较长({len(cleaned_content)}字符)，启用分块分析")
            chunks = DocumentParser.split_content(cleaned_content, chunk_size=35000, overlap=1500)
            logger.info(f"文档被拆分为 {len(chunks)} 个片段")
            
            # 分块分析
            all_results = []
            for i, chunk in enumerate(chunks, 1):
                logger.info(f"分析第 {i}/{len(chunks)} 个片段")
                try:
                    chunk_result = analyzer.analyze_document(chunk, images=image_paths if i == 1 else [])
                    all_results.append(chunk_result)
                except Exception as e:
                    logger.warning(f"第 {i} 个片段分析失败: {e}，继续处理下一片段")
            
            # 合并分析结果
            if not all_results:
                raise Exception("所有片段分析均失败")
            
            analysis_result = merge_analysis_results(all_results)
        else:
            # 单块分析
            analysis_result = analyzer.analyze_document(cleaned_content, images=image_paths)
        document.analysis_result = json.dumps(analysis_result, ensure_ascii=False)
        
        # 3. 更新状态
        document.status = DocumentStatus.COMPLETED
        db.commit()
        
        logger.info(f"文档分析完成: {document.filename}")
        return {
            "message": "文档分析完成",
            "document_id": document_id,
            "analysis_result": analysis_result
        }
        
    except Exception as e:
        document.status = DocumentStatus.FAILED
        document.error_message = str(e)
        db.commit()
        
        logger.error(f"文档分析失败: {e}")
        raise HTTPException(status_code=500, detail=f"文档分析失败: {str(e)}")


@router.post("/{document_id}/generate")
def generate_testcases(
    document_id: int,
    db: Session = Depends(get_db)
):
    """基于文档生成测试用例"""
    document = db.query(Document).filter(
        Document.id == document_id
    ).first()
    
    if not document:
        raise HTTPException(status_code=404, detail="文档不存在")
    
    if not document.analysis_result:
        raise HTTPException(status_code=400, detail="请先分析文档")
    
    try:
        # 解析分析结果（兼容旧格式）
        try:
            # 先尝试标准JSON解析
            analysis_result = json.loads(document.analysis_result)
        except json.JSONDecodeError:
            # 如果失败，尝试Python字典格式解析（兼容旧数据）
            logger.warning("标准JSON解析失败，尝试Python字典格式解析")
            analysis_result = ast.literal_eval(document.analysis_result)
            # 重新保存为标准JSON格式
            document.analysis_result = json.dumps(analysis_result, ensure_ascii=False)
            db.commit()
        
        # 删除该文档已有的测试用例（避免重复）
        deleted_count = db.query(TestCase).filter(
            TestCase.document_id == document_id
        ).delete()
        if deleted_count > 0:
            logger.info(f"删除已有测试用例: {deleted_count} 个")
            db.commit()
        
        # 生成测试用例
        logger.info("开始生成测试用例")
        generator = TestCaseGenerator()
        testcases = generator.generate_testcases(analysis_result)
        
        # 保存到数据库
        created_count = 0
        for tc_data in testcases:
            tc = TestCase(
                document_id=document_id,
                project_id=document.project_id,
                tc_id=tc_data.get('id', ''),
                name=tc_data.get('name', ''),
                priority=tc_data.get('priority', 'P1'),
                test_type=tc_data.get('type', '功能测试'),
                precondition=tc_data.get('precondition', ''),
                steps=tc_data.get('steps', ''),
                expected_result=tc_data.get('expected_result', '')
            )
            db.add(tc)
            created_count += 1
        
        db.commit()
        
        logger.info(f"测试用例生成完成: {created_count} 个")
        return {
            "message": "测试用例生成完成",
            "document_id": document_id,
            "testcase_count": created_count
        }
        
    except json.JSONDecodeError as e:
        logger.error(f"分析结果解析失败: {e}")
        raise HTTPException(status_code=500, detail=f"分析结果解析失败: {str(e)}")
    except Exception as e:
        db.rollback()
        logger.error(f"测试用例生成失败: {e}")
        raise HTTPException(status_code=500, detail=f"测试用例生成失败: {str(e)}")


@router.delete("/{document_id}")
def delete_document(
    document_id: int,
    db: Session = Depends(get_db)
):
    """删除文档"""
    document = db.query(Document).filter(
        Document.id == document_id
    ).first()
    
    if not document:
        raise HTTPException(status_code=404, detail="文档不存在")
    
    try:
        # 删除关联的测试用例
        db.query(TestCase).filter(
            TestCase.document_id == document_id
        ).delete()
        
        # 删除文件
        if os.path.exists(document.file_path):
            os.remove(document.file_path)
        
        # 删除图片目录和元数据
        images_dir = os.path.splitext(document.file_path)[0] + "_images"
        sidecar_path = document.file_path + ".images.json"
        if os.path.exists(images_dir):
            shutil.rmtree(images_dir)
        if os.path.exists(sidecar_path):
            os.remove(sidecar_path)
        
        # 删除文档记录
        db.delete(document)
        db.commit()
        
        logger.info(f"文档删除成功: {document.filename}")
        return {"message": "文档删除成功"}
        
    except Exception as e:
        db.rollback()
        logger.error(f"文档删除失败: {e}")
        raise HTTPException(status_code=500, detail=f"文档删除失败: {str(e)}")
