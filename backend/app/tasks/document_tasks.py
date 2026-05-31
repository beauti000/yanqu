from app.core.celery_app import celery_app
from app.core.database import SessionLocal
from app.models import document as document_model
from app.models import testcase as testcase_model
from app.services.document_parser import DocumentParser
from app.services.llm_analyzer import LLMAnalyzer
from app.services.testcase_generator import TestCaseGenerator
from loguru import logger
import json
import os


@celery_app.task(bind=True, max_retries=3)
def process_document_task(self, document_id: int):
    """
    异步处理文档: 解析、分析、生成测试用例
    
    Args:
        document_id: 文档ID
    """
    db = SessionLocal()
    
    try:
        # 获取文档
        document = db.query(document_model.Document).filter(
            document_model.Document.id == document_id
        ).first()
        
        if not document:
            logger.error(f"文档不存在: {document_id}")
            return {"error": "文档不存在"}
        
        # 更新状态为处理中
        document.status = document_model.DocumentStatus.PROCESSING
        db.commit()
        
        logger.info(f"开始处理文档: {document.filename}")
        
        # 步骤1: 解析文档
        self.update_state(state="PROGRESS", meta={"step": "parsing", "progress": 20})
        logger.info("步骤1: 解析文档")
        parsed_content = DocumentParser.parse_document(document.file_path, document.file_type)
        cleaned_content = DocumentParser.clean_content(parsed_content)
        document.parsed_content = cleaned_content
        
        # 加载图片元数据（Excel文件）
        sidecar_path = document.file_path + ".images.json"
        if os.path.exists(sidecar_path):
            with open(sidecar_path, 'r', encoding='utf-8') as f:
                document.images = f.read()
            logger.info(f"加载图片元数据: {sidecar_path}")
        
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
        
        db.commit()
        
        # 步骤2: LLM分析
        self.update_state(state="PROGRESS", meta={"step": "analyzing", "progress": 50})
        logger.info("步骤2: LLM分析")
        analyzer = LLMAnalyzer()
        analysis_result = analyzer.analyze_document(cleaned_content, images=image_paths)
        document.analysis_result = json.dumps(analysis_result, ensure_ascii=False)
        db.commit()
        
        # 步骤3: 生成测试用例
        self.update_state(state="PROGRESS", meta={"step": "generating", "progress": 80})
        logger.info("步骤3: 生成测试用例")
        generator = TestCaseGenerator()
        testcases = generator.generate_testcases(analysis_result)
        
        # 保存测试用例
        created_count = 0
        for tc_data in testcases:
            tc = testcase_model.TestCase(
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
        
        # 更新状态为完成
        document.status = document_model.DocumentStatus.COMPLETED
        db.commit()
        
        logger.info(f"文档处理完成: {document.filename}, 生成 {created_count} 个测试用例")
        
        return {
            "document_id": document_id,
            "status": "completed",
            "testcase_count": created_count
        }
        
    except Exception as exc:
        # 更新状态为失败
        document = db.query(document_model.Document).filter(
            document_model.Document.id == document_id
        ).first()
        
        if document:
            document.status = document_model.DocumentStatus.FAILED
            document.error_message = str(exc)
            db.commit()
        
        logger.error(f"文档处理失败: {exc}")
        
        # 重试
        raise self.exc_info[1].retry(exc=exc)
        
    finally:
        db.close()


@celery_app.task
def analyze_document_task(document_id: int):
    """
    异步分析文档(仅分析,不生成测试用例)
    
    Args:
        document_id: 文档ID
    """
    db = SessionLocal()
    
    try:
        document = db.query(document_model.Document).filter(
            document_model.Document.id == document_id
        ).first()
        
        if not document:
            return {"error": "文档不存在"}
        
        # 解析文档
        parsed_content = DocumentParser.parse_document(document.file_path, document.file_type)
        cleaned_content = DocumentParser.clean_content(parsed_content)
        document.parsed_content = cleaned_content
        
        # 加载并收集图片路径
        sidecar_path = document.file_path + ".images.json"
        if os.path.exists(sidecar_path):
            with open(sidecar_path, 'r', encoding='utf-8') as f:
                document.images = f.read()
        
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
        
        # LLM分析
        analyzer = LLMAnalyzer()
        analysis_result = analyzer.analyze_document(cleaned_content, images=image_paths)
        document.analysis_result = json.dumps(analysis_result, ensure_ascii=False)
        document.status = document_model.DocumentStatus.COMPLETED
        
        db.commit()
        
        return {
            "document_id": document_id,
            "status": "completed"
        }
        
    except Exception as e:
        document = db.query(document_model.Document).filter(
            document_model.Document.id == document_id
        ).first()
        
        if document:
            document.status = document_model.DocumentStatus.FAILED
            document.error_message = str(e)
            db.commit()
        
        logger.error(f"文档分析失败: {e}")
        return {"error": str(e)}
        
    finally:
        db.close()


@celery_app.task
def generate_testcases_task(document_id: int):
    """
    异步生成测试用例
    
    Args:
        document_id: 文档ID
    """
    db = SessionLocal()
    
    try:
        document = db.query(document_model.Document).filter(
            document_model.Document.id == document_id
        ).first()
        
        if not document:
            return {"error": "文档不存在"}
        
        if not document.analysis_result:
            return {"error": "文档未分析"}
        
        # 解析分析结果
        analysis_result = json.loads(document.analysis_result)
        
        # 生成测试用例
        generator = TestCaseGenerator()
        testcases = generator.generate_testcases(analysis_result)
        
        # 保存测试用例
        created_count = 0
        for tc_data in testcases:
            tc = testcase_model.TestCase(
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
        
        return {
            "document_id": document_id,
            "testcase_count": created_count
        }
        
    except Exception as e:
        logger.error(f"测试用例生成失败: {e}")
        return {"error": str(e)}
        
    finally:
        db.close()
