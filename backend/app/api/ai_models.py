from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from loguru import logger

from app.core.database import get_db
from app.models.ai_model import AIModelConfig
from app.schemas.ai_model import (
    AIModelConfigCreate,
    AIModelConfigUpdate,
    AIModelConfigResponse,
    mask_api_key
)
from app.services.model_config_manager import ModelConfigManager

router = APIRouter()


@router.get("/active")
def get_active_model():
    """获取当前正在使用的AI模型配置"""
    try:
        active_model = ModelConfigManager.get_active_model()
        
        # 脱敏API密钥
        active_model['api_key'] = mask_api_key(active_model['api_key'])
        
        return {
            "success": True,
            "model": active_model
        }
    except Exception as e:
        logger.error(f"获取当前活跃模型失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取当前活跃模型失败: {str(e)}")


@router.get("/stats")
def get_model_stats(
    db: Session = Depends(get_db)
):
    """获取模型配置统计信息"""
    try:
        total_count = db.query(AIModelConfig).count()
        enabled_count = db.query(AIModelConfig).filter(AIModelConfig.is_enabled == True).count()
        
        return {
            "total_models": total_count,
            "enabled_models": enabled_count,
            "disabled_models": total_count - enabled_count,
            "single_model_mode": enabled_count <= 1
        }
    except Exception as e:
        logger.error(f"获取模型统计信息失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取统计信息失败: {str(e)}")


@router.post("/", response_model=AIModelConfigResponse)
def create_model_config(
    model_config: AIModelConfigCreate,
    db: Session = Depends(get_db)
):
    """创建AI模型配置"""
    try:
        # 检查名称是否已存在
        existing = db.query(AIModelConfig).filter(AIModelConfig.name == model_config.name).first()
        if existing:
            raise HTTPException(status_code=400, detail=f"模型配置名称 '{model_config.name}' 已存在")
        
        # 如果新模型设置为启用，则禁用其他所有模型
        if model_config.is_enabled:
            disabled_count = db.query(AIModelConfig).filter(
                AIModelConfig.is_enabled == True
            ).update({"is_enabled": False})
            
            if disabled_count > 0:
                logger.info(f"创建启用模型时，自动禁用 {disabled_count} 个其他模型")
        
        db_model = AIModelConfig(
            name=model_config.name,
            model_type=model_config.model_type,
            api_key=model_config.api_key,
            api_url=model_config.api_url,
            model_version=model_config.model_version,
            input_price=model_config.input_price,
            output_price=model_config.output_price,
            is_enabled=model_config.is_enabled
        )
        db.add(db_model)
        db.commit()
        db.refresh(db_model)
        
        # 清除模型配置缓存
        ModelConfigManager.clear_cache()
        
        logger.info(f"AI模型配置创建成功: {db_model.name}{' [已启用]' if db_model.is_enabled else ''}")
        
        # 返回脱敏后的数据
        response = AIModelConfigResponse.from_orm(db_model)
        response.api_key = mask_api_key(db_model.api_key)
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"AI模型配置创建失败: {e}")
        raise HTTPException(status_code=500, detail=f"AI模型配置创建失败: {str(e)}")


@router.get("/", response_model=List[AIModelConfigResponse])
def list_model_configs(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """获取AI模型配置列表"""
    try:
        models = db.query(AIModelConfig).offset(skip).limit(limit).all()
        
        # 脱敏API密钥
        response_list = []
        for model in models:
            response = AIModelConfigResponse.from_orm(model)
            response.api_key = mask_api_key(model.api_key)
            response_list.append(response)
        
        return response_list
    except Exception as e:
        logger.error(f"获取AI模型配置列表失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取AI模型配置列表失败: {str(e)}")


@router.get("/{model_id}", response_model=AIModelConfigResponse)
def get_model_config(
    model_id: int,
    db: Session = Depends(get_db)
):
    """获取AI模型配置详情"""
    model = db.query(AIModelConfig).filter(AIModelConfig.id == model_id).first()
    if not model:
        raise HTTPException(status_code=404, detail="AI模型配置不存在")
    
    response = AIModelConfigResponse.from_orm(model)
    response.api_key = mask_api_key(model.api_key)
    return response


@router.put("/{model_id}", response_model=AIModelConfigResponse)
def update_model_config(
    model_id: int,
    model_update: AIModelConfigUpdate,
    db: Session = Depends(get_db)
):
    """更新AI模型配置"""
    try:
        model = db.query(AIModelConfig).filter(AIModelConfig.id == model_id).first()
        if not model:
            raise HTTPException(status_code=404, detail="AI模型配置不存在")
        
        # 如果更新了名称，检查是否与其他配置重名
        if model_update.name and model_update.name != model.name:
            existing = db.query(AIModelConfig).filter(
                AIModelConfig.name == model_update.name,
                AIModelConfig.id != model_id
            ).first()
            if existing:
                raise HTTPException(status_code=400, detail=f"模型配置名称 '{model_update.name}' 已存在")
        
        # 如果更新后将启用该模型，则禁用其他所有模型
        if model_update.is_enabled == True and not model.is_enabled:
            disabled_count = db.query(AIModelConfig).filter(
                AIModelConfig.is_enabled == True,
                AIModelConfig.id != model_id
            ).update({"is_enabled": False})
            
            if disabled_count > 0:
                logger.info(f"更新模型为启用状态时，自动禁用 {disabled_count} 个其他模型")
        
        update_data = model_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(model, field, value)
        
        db.commit()
        db.refresh(model)
        
        # 清除模型配置缓存
        ModelConfigManager.clear_cache()
        
        logger.info(f"AI模型配置更新成功: {model.name}{' [已启用]' if model.is_enabled else ''}")
        
        response = AIModelConfigResponse.from_orm(model)
        response.api_key = mask_api_key(model.api_key)
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"AI模型配置更新失败: {e}")
        raise HTTPException(status_code=500, detail=f"AI模型配置更新失败: {str(e)}")


@router.delete("/{model_id}")
def delete_model_config(
    model_id: int,
    db: Session = Depends(get_db)
):
    """删除AI模型配置"""
    try:
        model = db.query(AIModelConfig).filter(AIModelConfig.id == model_id).first()
        if not model:
            raise HTTPException(status_code=404, detail="AI模型配置不存在")
        
        db.delete(model)
        db.commit()
        
        # 清除模型配置缓存
        ModelConfigManager.clear_cache()
        
        logger.info(f"AI模型配置删除成功: {model.name}")
        return {"message": "AI模型配置删除成功"}
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"AI模型配置删除失败: {e}")
        raise HTTPException(status_code=500, detail=f"AI模型配置删除失败: {str(e)}")


@router.patch("/{model_id}/toggle", response_model=AIModelConfigResponse)
def toggle_model_config(
    model_id: int,
    db: Session = Depends(get_db)
):
    """切换AI模型启用/禁用状态（确保只有一个模型处于启用状态）"""
    try:
        model = db.query(AIModelConfig).filter(AIModelConfig.id == model_id).first()
        if not model:
            raise HTTPException(status_code=404, detail="AI模型配置不存在")
        
        # 如果即将启用该模型（当前是禁用状态）
        if not model.is_enabled:
            # 先禁用所有其他模型
            disabled_count = db.query(AIModelConfig).filter(
                AIModelConfig.is_enabled == True,
                AIModelConfig.id != model_id
            ).update({"is_enabled": False})
            
            if disabled_count > 0:
                logger.info(f"自动禁用 {disabled_count} 个其他模型，准备启用: {model.name}")
            
            # 启用当前模型
            model.is_enabled = True
            logger.info(f"启用AI模型: {model.name}（已自动禁用其他所有模型）")
        else:
            # 如果即将禁用该模型（当前是启用状态）
            model.is_enabled = False
            logger.info(f"禁用AI模型: {model.name}（系统将回退到环境变量配置）")
        
        db.commit()
        db.refresh(model)
        
        # 清除模型配置缓存（启用状态变化会影响当前使用的模型）
        ModelConfigManager.clear_cache()
        
        status = "启用" if model.is_enabled else "禁用"
        logger.info(f"AI模型配置{status}: {model.name}")
        
        response = AIModelConfigResponse.from_orm(model)
        response.api_key = mask_api_key(model.api_key)
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"切换AI模型配置状态失败: {e}")
        raise HTTPException(status_code=500, detail=f"切换状态失败: {str(e)}")
