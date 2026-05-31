"""
AI模型配置管理器
负责从数据库动态读取AI模型配置，支持缓存机制和环境变量回退
"""
from typing import Dict, Optional
from datetime import datetime, timedelta
from loguru import logger


class ModelConfigManager:
    """AI模型配置管理器 - 支持数据库配置和环境变量回退"""
    
    # 类级别缓存，避免频繁查询数据库
    _cache = {
        'config': None,
        'timestamp': None,
        'ttl': 300  # 5分钟缓存（秒）
    }
    
    @classmethod
    def get_active_model(cls) -> Dict:
        """
        获取当前启用的模型配置
        
        优先级：
        1. 数据库缓存（5分钟TTL）
        2. 数据库查询（is_enabled=True）
        3. 环境变量回退
        
        Returns:
            模型配置字典，包含：
            - name: 配置名称
            - model_type: 模型类型
            - api_key: API密钥
            - api_url: API地址
            - model_version: 模型版本
            - input_price: 输入价格
            - output_price: 输出价格
            - source: 配置来源（数据库配置/环境变量）
        """
        # 1. 检查缓存是否有效
        if cls._is_cache_valid():
            logger.debug("使用缓存的AI模型配置")
            return cls._cache['config']
        
        # 2. 尝试从数据库获取启用的模型
        try:
            model_config = cls._get_model_from_database()
            if model_config:
                logger.info(f"从数据库加载AI模型配置: {model_config['name']}")
                cls._update_cache(model_config)
                return model_config
        except Exception as e:
            logger.error(f"从数据库获取AI模型配置失败: {e}")
        
        # 3. 回退到环境变量配置
        logger.warning("数据库中没有启用的模型配置，回退到环境变量配置")
        fallback_config = cls._get_fallback_config()
        cls._update_cache(fallback_config)
        return fallback_config
    
    @classmethod
    def clear_cache(cls):
        """
        清除缓存
        在模型配置更新时调用，确保下次获取时使用最新配置
        """
        cls._cache['config'] = None
        cls._cache['timestamp'] = None
        logger.info("AI模型配置缓存已清除")
    
    @classmethod
    def _is_cache_valid(cls) -> bool:
        """检查缓存是否有效"""
        if cls._cache['config'] is None or cls._cache['timestamp'] is None:
            return False
        
        # 检查是否超过TTL
        now = datetime.now()
        if now - cls._cache['timestamp'] > timedelta(seconds=cls._cache['ttl']):
            logger.debug("AI模型配置缓存已过期")
            return False
        
        return True
    
    @classmethod
    def _update_cache(cls, config: Dict):
        """更新缓存"""
        cls._cache['config'] = config
        cls._cache['timestamp'] = datetime.now()
    
    @classmethod
    def _get_model_from_database(cls) -> Optional[Dict]:
        """
        从数据库获取启用的模型配置（单一模型模式）
        
        Returns:
            模型配置字典，如果没有启用的模型则返回None
        """
        from app.core.database import SessionLocal
        from app.models.ai_model import AIModelConfig
        
        db = SessionLocal()
        try:
            # 查询所有 is_enabled=True 的配置
            enabled_models = db.query(AIModelConfig).filter(
                AIModelConfig.is_enabled == True
            ).all()
            
            if not enabled_models:
                logger.debug("数据库中没有启用的AI模型配置")
                return None
            
            # 单一模型模式：应该只有一个启用模型
            if len(enabled_models) > 1:
                logger.warning(
                    f"检测到 {len(enabled_models)} 个启用的模型，"
                    f"这违反了单一模型模式。将使用第一个: {enabled_models[0].name}"
                )
            
            enabled_model = enabled_models[0]
            
            # 构建配置字典
            model_config = {
                'id': enabled_model.id,
                'name': enabled_model.name,
                'model_type': enabled_model.model_type,
                'api_key': enabled_model.api_key,
                'api_url': enabled_model.api_url,
                'model_version': enabled_model.model_version,
                'input_price': enabled_model.input_price,
                'output_price': enabled_model.output_price,
                'is_enabled': enabled_model.is_enabled,
                'source': '数据库配置'
            }
            
            logger.info(
                f"数据库AI模型配置: {enabled_model.name} "
                f"({enabled_model.model_type}), "
                f"版本: {enabled_model.model_version}, "
                f"模式: 单一模型"
            )
            
            return model_config
            
        except Exception as e:
            logger.error(f"查询数据库AI模型配置失败: {e}")
            raise
        finally:
            db.close()
    
    @classmethod
    def _get_fallback_config(cls) -> Dict:
        """
        获取环境变量回退配置
        
        Returns:
            环境变量配置字典
        """
        from app.config import get_settings
        
        settings = get_settings()
        
        fallback_config = {
            'name': settings.LLM_MODEL_ID,
            'model_type': '智谱AI',
            'api_key': settings.LLM_API_KEY,
            'api_url': settings.LLM_BASE_URL,
            'model_version': settings.LLM_MODEL_ID,
            'input_price': 0.0,
            'output_price': 0.0,
            'is_enabled': True,
            'source': '环境变量 (.env)'
        }
        
        logger.info(
            f"环境变量AI模型配置: {settings.LLM_MODEL_ID} "
            f"(来源: .env文件)"
        )
        
        return fallback_config
    
    @classmethod
    def log_model_info(cls, config: Optional[Dict] = None):
        """
        记录模型配置信息到日志
        
        Args:
            config: 模型配置字典，如果不提供则自动获取
        """
        if config is None:
            config = cls.get_active_model()
        
        logger.info("=" * 60)
        logger.info("AI模型配置信息:")
        logger.info(f"  模型名称: {config['name']}")
        logger.info(f"  模型版本: {config.get('model_version', 'N/A')}")
        logger.info(f"  模型类型: {config['model_type']}")
        logger.info(f"  API地址: {config['api_url']}")
        logger.info(f"  配置来源: {config['source']}")
        logger.info(
            f"  价格配置: "
            f"输入¥{config['input_price']}/M tokens, "
            f"输出¥{config['output_price']}/M tokens"
        )
        logger.info("=" * 60)
