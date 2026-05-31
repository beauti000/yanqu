from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse, Response
from sqlalchemy.orm import Session
from typing import List
from loguru import logger
import json

from app.core.database import get_db
from app.models import testcase as testcase_model
from app.models import project as project_model
from app.services.export_service import ExportService

router = APIRouter()


@router.post("/project/{project_id}/excel")
def export_to_excel(
    project_id: int,
    db: Session = Depends(get_db)
):
    """导出项目测试用例到Excel"""
    # 验证项目是否存在
    project = db.query(project_model.Project).filter(
        project_model.Project.id == project_id
    ).first()
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")
    
    try:
        # 获取所有测试用例
        testcases = db.query(testcase_model.TestCase).filter(
            testcase_model.TestCase.project_id == project_id
        ).order_by(
            testcase_model.TestCase.priority,
            testcase_model.TestCase.category
        ).all()
        
        if not testcases:
            raise HTTPException(status_code=404, detail="没有可导出的测试用例")
        
        # 转换为字典格式
        testcase_dicts = []
        for tc in testcases:
            testcase_dicts.append({
                'title': tc.title,
                'priority': tc.priority.value if hasattr(tc.priority, 'value') else tc.priority,
                'category': tc.category.value if hasattr(tc.category, 'value') else tc.category,
                'precondition': tc.precondition,
                'steps': json.loads(tc.steps) if tc.steps else [],
                'expected_result': tc.expected_result,
                'actual_result': tc.actual_result,
                'status': tc.status.value if hasattr(tc.status, 'value') else tc.status,
                'tags': tc.tags,
                'notes': tc.notes
            })
        
        # 导出Excel
        excel_data = ExportService.export_to_excel(testcase_dicts, project.name)
        
        logger.info(f"Excel导出成功: {project.name}")
        return StreamingResponse(
            iter([excel_data]),
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f"attachment; filename={project.name}_testcases.xlsx"}
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Excel导出失败: {e}")
        raise HTTPException(status_code=500, detail=f"Excel导出失败: {str(e)}")


@router.post("/project/{project_id}/json")
def export_to_json(
    project_id: int,
    db: Session = Depends(get_db)
):
    """导出项目测试用例到JSON"""
    # 验证项目是否存在
    project = db.query(project_model.Project).filter(
        project_model.Project.id == project_id
    ).first()
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")
    
    try:
        # 获取所有测试用例
        testcases = db.query(testcase_model.TestCase).filter(
            testcase_model.TestCase.project_id == project_id
        ).order_by(
            testcase_model.TestCase.priority,
            testcase_model.TestCase.category
        ).all()
        
        if not testcases:
            raise HTTPException(status_code=404, detail="没有可导出的测试用例")
        
        # 转换为字典格式
        testcase_dicts = []
        for tc in testcases:
            testcase_dicts.append({
                'id': tc.id,
                'title': tc.title,
                'priority': tc.priority.value if hasattr(tc.priority, 'value') else tc.priority,
                'category': tc.category.value if hasattr(tc.category, 'value') else tc.category,
                'precondition': tc.precondition,
                'steps': json.loads(tc.steps) if tc.steps else [],
                'expected_result': tc.expected_result,
                'actual_result': tc.actual_result,
                'status': tc.status.value if hasattr(tc.status, 'value') else tc.status,
                'tags': tc.tags,
                'notes': tc.notes,
                'created_at': tc.created_at.isoformat() if tc.created_at else None,
                'updated_at': tc.updated_at.isoformat() if tc.updated_at else None
            })
        
        # 导出JSON
        json_data = ExportService.export_to_json(testcase_dicts)
        
        logger.info(f"JSON导出成功: {project.name}")
        return Response(
            content=json_data,
            media_type="application/json",
            headers={"Content-Disposition": f"attachment; filename={project.name}_testcases.json"}
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"JSON导出失败: {e}")
        raise HTTPException(status_code=500, detail=f"JSON导出失败: {str(e)}")


@router.get("/project/{project_id}/html")
def export_to_html(
    project_id: int,
    db: Session = Depends(get_db)
):
    """导出项目测试用例到HTML报告"""
    # 验证项目是否存在
    project = db.query(project_model.Project).filter(
        project_model.Project.id == project_id
    ).first()
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")
    
    try:
        # 获取所有测试用例
        testcases = db.query(testcase_model.TestCase).filter(
            testcase_model.TestCase.project_id == project_id
        ).order_by(
            testcase_model.TestCase.priority,
            testcase_model.TestCase.category
        ).all()
        
        if not testcases:
            raise HTTPException(status_code=404, detail="没有可导出的测试用例")
        
        # 转换为字典格式
        testcase_dicts = []
        for tc in testcases:
            testcase_dicts.append({
                'title': tc.title,
                'priority': tc.priority.value if hasattr(tc.priority, 'value') else tc.priority,
                'category': tc.category.value if hasattr(tc.category, 'value') else tc.category,
                'precondition': tc.precondition,
                'steps': json.loads(tc.steps) if tc.steps else [],
                'expected_result': tc.expected_result,
                'tags': tc.tags
            })
        
        # 导出HTML
        html_content = ExportService.export_to_html(testcase_dicts, project.name)
        
        logger.info(f"HTML导出成功: {project.name}")
        return Response(
            content=html_content,
            media_type="text/html",
            headers={"Content-Disposition": f"attachment; filename={project.name}_testcases.html"}
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"HTML导出失败: {e}")
        raise HTTPException(status_code=500, detail=f"HTML导出失败: {str(e)}")
