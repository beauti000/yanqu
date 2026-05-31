from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import List, Optional
from loguru import logger
import json

from app.core.database import get_db
from app.models import testcase as testcase_model
from app.models import document as document_model
from app.schemas import testcase as testcase_schema
from app.services.export_service import ExportService

router = APIRouter()


def model_to_dict(model):
    """将SQLAlchemy模型对象转换为字典，处理枚举字段"""
    result = {}
    for column in model.__table__.columns:
        value = getattr(model, column.name)
        # 处理枚举类型：转换为枚举的value值或字符串
        if hasattr(value, 'value'):
            result[column.name] = value.value
        else:
            result[column.name] = value
    return result


@router.post("/", response_model=testcase_schema.TestCaseResponse)
def create_testcase(
    testcase: testcase_schema.TestCaseCreate,
    db: Session = Depends(get_db)
):
    """创建测试用例"""
    # 验证文档是否存在
    document = db.query(document_model.Document).filter(
        document_model.Document.id == testcase.document_id
    ).first()
    if not document:
        raise HTTPException(status_code=404, detail="文档不存在")
    
    try:
        db_testcase = testcase_model.TestCase(
            document_id=testcase.document_id,
            project_id=testcase.project_id,
            tc_id=testcase.tc_id,
            name=testcase.name,
            priority=testcase.priority,
            test_type=testcase.test_type,
            precondition=testcase.precondition,
            steps=testcase.steps,
            expected_result=testcase.expected_result,
            notes=testcase.notes
        )
        db.add(db_testcase)
        db.commit()
        db.refresh(db_testcase)
        
        logger.info(f"测试用例创建成功: {db_testcase.name}")
        return db_testcase
        
    except Exception as e:
        db.rollback()
        logger.error(f"测试用例创建失败: {e}")
        raise HTTPException(status_code=500, detail=f"测试用例创建失败: {str(e)}")


@router.get("/document/{document_id}")
def list_testcases_by_document(
    document_id: int,
    skip: int = 0,
    limit: int = 100,
    priority: Optional[str] = Query(None, description="筛选优先级: P0/P1/P2/P3"),
    test_type: Optional[str] = Query(None, description="筛选测试类型: 功能测试/逻辑测试/配置测试/异常测试"),
    status: Optional[str] = Query(None, description="筛选状态: draft/ready/passed/failed/blocked"),
    db: Session = Depends(get_db)
):
    """获取文档关联的测试用例列表"""
    try:
        # 验证文档是否存在
        document = db.query(document_model.Document).filter(
            document_model.Document.id == document_id
        ).first()
        if not document:
            raise HTTPException(status_code=404, detail="文档不存在")
        
        query = db.query(testcase_model.TestCase).filter(
            testcase_model.TestCase.document_id == document_id
        )
        
        # 应用筛选条件
        if priority:
            query = query.filter(testcase_model.TestCase.priority == priority)
        if test_type:
            # 使用字符串模糊匹配，兼容枚举值和中文类型名
            from sqlalchemy import or_, func
            # 测试类型映射：将中文类型映射到可能的枚举值
            type_mapping = {
                '功能测试': ['功能测试', 'FUNCTIONAL', 'functional'],
                '逻辑测试': ['逻辑测试', 'LOGIC', 'logic'],
                '配置测试': ['配置测试', 'CONFIG', 'config', '边界测试'],
                '异常测试': ['异常测试', 'EXCEPTION', 'exception'],
                '性能测试': ['性能测试', 'PERFORMANCE', 'performance'],
                'UI测试': ['UI测试', 'UI', 'ui', '界面测试']
            }
            
            possible_types = type_mapping.get(test_type, [test_type])
            # 使用 OR 条件匹配所有可能的类型值
            type_conditions = [
                func.lower(testcase_model.TestCase.test_type) == pt.lower() 
                for pt in possible_types
            ]
            query = query.filter(or_(*type_conditions))
        if status:
            query = query.filter(testcase_model.TestCase.status == status)
        
        # 获取总数
        total = query.count()
        
        # 分页，按优先级和创建时间排序
        testcases = query.order_by(
            testcase_model.TestCase.priority,
            testcase_model.TestCase.created_at
        ).offset(skip).limit(limit).all()
        
        logger.info(f"获取文档 {document_id} 的测试用例: {total} 个")
        
        # 转换为字典，处理枚举字段
        testcases_data = []
        for tc in testcases:
            tc_dict = {}
            for column in tc.__table__.columns:
                value = getattr(tc, column.name)
                if hasattr(value, 'value'):
                    tc_dict[column.name] = value.value
                else:
                    tc_dict[column.name] = value
            testcases_data.append(tc_dict)
        
        logger.info(f"转换后的test_type类型: {type(testcases_data[0]['test_type']) if testcases_data else 'N/A'}")
        
        # 直接返回字典格式
        return {
            "total": total,
            "testcases": testcases_data
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取文档测试用例列表失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取测试用例列表失败: {str(e)}")


@router.get("/project/{project_id}")
def list_testcases_by_project(
    project_id: int,
    skip: int = 0,
    limit: int = 100,
    priority: Optional[str] = Query(None, description="筛选优先级: P0/P1/P2/P3"),
    category: Optional[str] = Query(None, description="筛选分类: 功能测试/逻辑测试/配置测试/异常测试"),
    status: Optional[str] = Query(None, description="筛选状态: draft/ready/passed/failed/blocked"),
    db: Session = Depends(get_db)
):
    """获取项目的测试用例列表"""
    try:
        query = db.query(testcase_model.TestCase).filter(
            testcase_model.TestCase.project_id == project_id
        )
        
        # 应用筛选条件
        if priority:
            query = query.filter(testcase_model.TestCase.priority == priority)
        if category:
            # 使用字符串模糊匹配，兼容枚举值和中文类型名
            from sqlalchemy import or_, func
            type_mapping = {
                '功能测试': ['功能测试', 'FUNCTIONAL', 'functional'],
                '逻辑测试': ['逻辑测试', 'LOGIC', 'logic'],
                '配置测试': ['配置测试', 'CONFIG', 'config', '边界测试'],
                '异常测试': ['异常测试', 'EXCEPTION', 'exception'],
                '性能测试': ['性能测试', 'PERFORMANCE', 'performance'],
                'UI测试': ['UI测试', 'UI', 'ui', '界面测试']
            }
            possible_types = type_mapping.get(category, [category])
            type_conditions = [
                func.lower(testcase_model.TestCase.test_type) == pt.lower()
                for pt in possible_types
            ]
            query = query.filter(or_(*type_conditions))
        if status:
            query = query.filter(testcase_model.TestCase.status == status)
        
        # 获取总数
        total = query.count()
        
        # 分页
        testcases = query.order_by(
            testcase_model.TestCase.priority,
            testcase_model.TestCase.created_at
        ).offset(skip).limit(limit).all()
        
        # 转换为字典，处理枚举字段
        testcases_data = [model_to_dict(tc) for tc in testcases]
        
        return {
            "total": total,
            "testcases": testcases_data
        }
        
    except Exception as e:
        logger.error(f"获取测试用例列表失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取测试用例列表失败: {str(e)}")


@router.get("/{testcase_id}", response_model=testcase_schema.TestCaseResponse)
def get_testcase(
    testcase_id: int,
    db: Session = Depends(get_db)
):
    """获取测试用例详情"""
    testcase = db.query(testcase_model.TestCase).filter(
        testcase_model.TestCase.id == testcase_id
    ).first()
    
    if not testcase:
        raise HTTPException(status_code=404, detail="测试用例不存在")
    
    return testcase


@router.put("/{testcase_id}", response_model=testcase_schema.TestCaseResponse)
def update_testcase(
    testcase_id: int,
    testcase_update: testcase_schema.TestCaseUpdate,
    db: Session = Depends(get_db)
):
    """更新测试用例"""
    testcase = db.query(testcase_model.TestCase).filter(
        testcase_model.TestCase.id == testcase_id
    ).first()
    
    if not testcase:
        raise HTTPException(status_code=404, detail="测试用例不存在")
    
    try:
        update_data = testcase_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(testcase, field, value)
        
        db.commit()
        db.refresh(testcase)
        
        logger.info(f"测试用例更新成功: {testcase.title}")
        return testcase
        
    except Exception as e:
        db.rollback()
        logger.error(f"测试用例更新失败: {e}")
        raise HTTPException(status_code=500, detail=f"测试用例更新失败: {str(e)}")


@router.delete("/{testcase_id}")
def delete_testcase(
    testcase_id: int,
    db: Session = Depends(get_db)
):
    """删除测试用例"""
    testcase = db.query(testcase_model.TestCase).filter(
        testcase_model.TestCase.id == testcase_id
    ).first()
    
    if not testcase:
        raise HTTPException(status_code=404, detail="测试用例不存在")
    
    try:
        db.delete(testcase)
        db.commit()
        
        logger.info(f"测试用例删除成功: {testcase.title}")
        return {"message": "测试用例删除成功"}
        
    except Exception as e:
        db.rollback()
        logger.error(f"测试用例删除失败: {e}")
        raise HTTPException(status_code=500, detail=f"测试用例删除失败: {str(e)}")


@router.post("/batch-update-status")
def batch_update_status(
    testcase_ids: List[int],
    status: str,
    db: Session = Depends(get_db)
):
    """批量更新测试用例状态"""
    try:
        updated_count = db.query(testcase_model.TestCase).filter(
            testcase_model.TestCase.id.in_(testcase_ids)
        ).update(
            {testcase_model.TestCase.status: status},
            synchronize_session=False
        )
        db.commit()
        
        logger.info(f"批量更新测试用例状态: {updated_count} 个")
        return {
            "message": "批量更新成功",
            "updated_count": updated_count
        }
        
    except Exception as e:
        db.rollback()
        logger.error(f"批量更新测试用例状态失败: {e}")
        raise HTTPException(status_code=500, detail=f"批量更新失败: {str(e)}")


@router.get("/statistics/{project_id}")
def get_testcase_statistics(
    project_id: int,
    db: Session = Depends(get_db)
):
    """获取测试用例统计信息"""
    try:
        # 按优先级统计
        priority_stats = {}
        for p in ['P0', 'P1', 'P2', 'P3']:
            count = db.query(testcase_model.TestCase).filter(
                testcase_model.TestCase.project_id == project_id,
                testcase_model.TestCase.priority == p
            ).count()
            priority_stats[p] = count
        
        # 按测试类型统计
        test_type_stats = {}
        for t in ['功能测试', '逻辑测试', '配置测试', '异常测试', '性能测试', 'UI测试']:
            count = db.query(testcase_model.TestCase).filter(
                testcase_model.TestCase.project_id == project_id,
                testcase_model.TestCase.test_type == t
            ).count()
            test_type_stats[t] = count
        
        # 按状态统计
        status_stats = {}
        for s in ['draft', 'ready', 'passed', 'failed', 'blocked']:
            count = db.query(testcase_model.TestCase).filter(
                testcase_model.TestCase.project_id == project_id,
                testcase_model.TestCase.status == s
            ).count()
            status_stats[s] = count
        
        # 总数
        total = db.query(testcase_model.TestCase).filter(
            testcase_model.TestCase.project_id == project_id
        ).count()
        
        return {
            "project_id": project_id,
            "total": total,
            "by_priority": priority_stats,
            "by_test_type": test_type_stats,
            "by_status": status_stats
        }
        
    except Exception as e:
        logger.error(f"获取测试用例统计信息失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取统计信息失败: {str(e)}")


@router.post("/document/{document_id}/export/excel")
def export_document_testcases_to_excel(
    document_id: int,
    priority: Optional[str] = Query(None, description="筛选优先级: P0/P1/P2/P3"),
    test_type: Optional[str] = Query(None, description="筛选测试类型: 功能测试/逻辑测试/配置测试/异常测试"),
    status: Optional[str] = Query(None, description="筛选状态: draft/ready/passed/failed/blocked"),
    db: Session = Depends(get_db)
):
    """导出文档关联的测试用例到Excel"""
    try:
        # 验证文档是否存在
        document = db.query(document_model.Document).filter(
            document_model.Document.id == document_id
        ).first()
        if not document:
            raise HTTPException(status_code=404, detail="文档不存在")
        
        query = db.query(testcase_model.TestCase).filter(
            testcase_model.TestCase.document_id == document_id
        )
        
        # 应用筛选条件（与 list_testcases_by_document 保持一致）
        if priority:
            query = query.filter(testcase_model.TestCase.priority == priority)
        if test_type:
            from sqlalchemy import or_, func
            type_mapping = {
                '功能测试': ['功能测试', 'FUNCTIONAL', 'functional'],
                '逻辑测试': ['逻辑测试', 'LOGIC', 'logic'],
                '配置测试': ['配置测试', 'CONFIG', 'config', '边界测试'],
                '异常测试': ['异常测试', 'EXCEPTION', 'exception'],
                '性能测试': ['性能测试', 'PERFORMANCE', 'performance'],
                'UI测试': ['UI测试', 'UI', 'ui', '界面测试']
            }
            possible_types = type_mapping.get(test_type, [test_type])
            type_conditions = [
                func.lower(testcase_model.TestCase.test_type) == pt.lower() 
                for pt in possible_types
            ]
            query = query.filter(or_(*type_conditions))
        if status:
            query = query.filter(testcase_model.TestCase.status == status)
        
        testcases = query.order_by(
            testcase_model.TestCase.priority,
            testcase_model.TestCase.created_at
        ).all()
        
        if not testcases:
            raise HTTPException(status_code=404, detail="没有可导出的测试用例")
        
        # 转换为字典格式
        testcase_dicts = []
        for tc in testcases:
            tc_dict = model_to_dict(tc)
            # 处理 steps 字段，可能是列表或字符串
            steps = tc_dict.get('steps', '')
            if isinstance(steps, list):
                # 将列表转换为换行分隔的字符串
                steps = '\n'.join([f"{i+1}. {s}" for i, s in enumerate(steps)])
            testcase_dicts.append({
                'tc_id': tc_dict.get('tc_id', ''),
                'name': tc_dict.get('name', ''),
                'precondition': tc_dict.get('precondition', ''),
                'steps': steps,
                'expected_result': tc_dict.get('expected_result', ''),
                'priority': tc_dict.get('priority', 'P1'),
                'test_type': tc_dict.get('test_type', '')
            })
        
        # 生成文件名
        filename_base = document.filename.rsplit('.', 1)[0] if document.filename else f"document_{document_id}"
        filename = f"{filename_base}_testcases.xlsx"
        
        # 导出Excel
        excel_data = ExportService.export_to_excel(testcase_dicts, filename_base)
        
        logger.info(f"文档测试用例导出成功: {document.filename}, {len(testcase_dicts)} 个测试用例")
        from starlette.responses import Response
        from urllib.parse import quote
        headers = {
            "Content-Disposition": f"attachment; filename*=UTF-8''{quote(filename)}"
        }
        return Response(
            content=excel_data,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers=headers
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"导出Excel失败: {e}")
        raise HTTPException(status_code=500, detail=f"导出Excel失败: {str(e)}")
