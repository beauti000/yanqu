from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from loguru import logger

from app.core.database import get_db
from app.models import project as project_model
from app.schemas import project as project_schema

router = APIRouter()


@router.post("/", response_model=project_schema.ProjectResponse)
def create_project(
    project: project_schema.ProjectCreate,
    db: Session = Depends(get_db)
):
    """创建新项目"""
    try:
        db_project = project_model.Project(
            name=project.name,
            description=project.description
        )
        db.add(db_project)
        db.commit()
        db.refresh(db_project)
        
        logger.info(f"项目创建成功: {db_project.name}")
        return db_project
        
    except Exception as e:
        db.rollback()
        logger.error(f"项目创建失败: {e}")
        raise HTTPException(status_code=500, detail=f"项目创建失败: {str(e)}")


@router.get("/", response_model=List[project_schema.ProjectResponse])
def list_projects(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """获取项目列表"""
    try:
        projects = db.query(project_model.Project).offset(skip).limit(limit).all()
        return projects
    except Exception as e:
        logger.error(f"获取项目列表失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取项目列表失败: {str(e)}")


@router.get("/{project_id}", response_model=project_schema.ProjectResponse)
def get_project(
    project_id: int,
    db: Session = Depends(get_db)
):
    """获取项目详情"""
    project = db.query(project_model.Project).filter(project_model.Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")
    return project


@router.put("/{project_id}", response_model=project_schema.ProjectResponse)
def update_project(
    project_id: int,
    project_update: project_schema.ProjectUpdate,
    db: Session = Depends(get_db)
):
    """更新项目"""
    try:
        project = db.query(project_model.Project).filter(project_model.Project.id == project_id).first()
        if not project:
            raise HTTPException(status_code=404, detail="项目不存在")
        
        update_data = project_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(project, field, value)
        
        db.commit()
        db.refresh(project)
        
        logger.info(f"项目更新成功: {project.name}")
        return project
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"项目更新失败: {e}")
        raise HTTPException(status_code=500, detail=f"项目更新失败: {str(e)}")


@router.delete("/{project_id}")
def delete_project(
    project_id: int,
    db: Session = Depends(get_db)
):
    """删除项目"""
    try:
        project = db.query(project_model.Project).filter(project_model.Project.id == project_id).first()
        if not project:
            raise HTTPException(status_code=404, detail="项目不存在")
        
        db.delete(project)
        db.commit()
        
        logger.info(f"项目删除成功: {project.name}")
        return {"message": "项目删除成功"}
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"项目删除失败: {e}")
        raise HTTPException(status_code=500, detail=f"项目删除失败: {str(e)}")
