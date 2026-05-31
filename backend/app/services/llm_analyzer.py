from openai import OpenAI
from app.config import get_settings
from loguru import logger
import json
import os
import base64
import io
from typing import Dict, List, Optional, Any
from tenacity import retry, stop_after_attempt, wait_exponential

try:
    from PIL import Image as PILImage
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False


class LLMClient:
    """LLM客户端 (支持动态模型切换)"""
    
    def __init__(self, model_config: Optional[Dict] = None):
        """
        初始化LLM客户端
        
        Args:
            model_config: 可选的模型配置字典，如果不提供则自动从数据库加载
        """
        if model_config is None:
            # 从ModelConfigManager获取当前配置
            from app.services.model_config_manager import ModelConfigManager
            model_config = ModelConfigManager.get_active_model()
        
        self.model_name = model_config['name']
        self.model_version = model_config.get('model_version') or model_config['name']
        self.config_source = model_config.get('source', 'unknown')
        
        # 初始化OpenAI客户端
        self.client = OpenAI(
            api_key=model_config['api_key'],
            base_url=model_config['api_url']
        )
        self.model = self.model_version
        
        # 记录初始化日志
        logger.info(
            f"LLM客户端初始化 - 模型: {self.model_name} ({self.model_version}), "
            f"来源: {self.config_source}"
        )
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=4, max=10)
    )
    def chat_completion(
        self,
        messages: List[Dict[str, Any]],
        temperature: float = 0.7,
        max_tokens: int = 4000,
        response_format: Optional[Dict] = None
    ) -> str:
        """
        调用LLM生成回复（支持多模态消息）
        
        Args:
            messages: 消息列表，支持多模态格式
            temperature: 温度参数
            max_tokens: 最大token数
            response_format: 响应格式
            
        Returns:
            LLM生成的文本
        """
        try:
            kwargs = {
                "model": self.model,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens
            }
            
            # 智谱AI可能不支持response_format,需要条件判断
            if response_format:
                try:
                    kwargs["response_format"] = response_format
                except:
                    # 如果不支持,在消息中提示返回JSON格式
                    logger.warning("当前模型不支持response_format参数")
            
            response = self.client.chat.completions.create(**kwargs)
            
            content = response.choices[0].message.content
            logger.info(f"LLM调用成功, 模型: {self.model_name} ({self.model}), 返回长度: {len(content)}")
            return content
            
        except Exception as e:
            logger.error(f"LLM调用失败: {e}")
            raise


class LLMAnalyzer:
    """LLM分析服务"""
    
    def __init__(self):
        # 不再在初始化时创建固定客户端，支持动态切换
        pass
    
    def _get_client(self) -> LLMClient:
        """
        获取LLM客户端（支持动态切换）
        
        Returns:
            LLMClient实例
        """
        return LLMClient()
    
    def analyze_document(self, content: str, images: Optional[List[str]] = None) -> Dict:
        """
        分析策划文档,提取关键信息（支持图片输入）
        
        Args:
            content: 文档内容
            images: 可选的图片文件路径列表
            
        Returns:
            分析结果字典
        """
        prompt = self._build_analysis_prompt(content)
        
        # 构建系统消息
        system_content = """你是一个资深的游戏测试工程师,拥有10年以上的游戏测试经验。
你擅长从游戏策划文档中识别关键功能点、业务逻辑、边界条件和异常场景。
你的分析应该全面、细致,并且能够发现潜在的测试风险点。"""
        
        if images:
            system_content += """

【重要提示】本次分析的文档包含图片附件（如UI截图、流程图、数值配置表截图等）。
请仔细分析这些图片内容，将其中的界面元素、流程节点、数值关系、状态变化等信息纳入分析结果。
图片中的信息可能与文字内容互补或提供更详细的视觉细节，请务必结合图片内容进行全面分析。"""
        
        messages = [
            {"role": "system", "content": system_content}
        ]
        
        # 构建用户消息（支持多模态）
        if images and len(images) > 0:
            user_content: List[Dict[str, Any]] = [
                {"type": "text", "text": prompt}
            ]
            
            # 添加图片（限制最多10张，避免超token）
            added_count = 0
            max_images = 10
            for img_path in images[:max_images]:
                if not os.path.exists(img_path):
                    logger.warning(f"图片文件不存在，跳过: {img_path}")
                    continue
                
                base64_data = self._encode_image_to_base64(img_path)
                if base64_data:
                    ext = os.path.splitext(img_path)[1].lstrip('.').lower()
                    if ext == 'jpg':
                        ext = 'jpeg'
                    mime_type = f"image/{ext}" if ext in ('png', 'jpeg', 'gif', 'webp', 'bmp') else "image/png"
                    
                    user_content.append({
                        "type": "image_url",
                        "image_url": {"url": f"data:{mime_type};base64,{base64_data}"}
                    })
                    added_count += 1
            
            if added_count > 0:
                logger.info(f"成功嵌入 {added_count} 张图片到分析请求中")
            
            messages.append({"role": "user", "content": user_content})
        else:
            messages.append({"role": "user", "content": prompt})
        
        try:
            # 动态获取客户端，支持模型切换
            client = self._get_client()
            response = client.chat_completion(
                messages=messages,
                temperature=0.3,  # 较低温度以获得更一致的结果
                max_tokens=8000,
                response_format={"type": "json_object"}
            )
            
            analysis_result = json.loads(response)
            logger.info("文档分析完成")
            return analysis_result
            
        except Exception as e:
            logger.error(f"文档分析失败: {e}")
            raise
    
    @staticmethod
    def _encode_image_to_base64(image_path: str, max_size_bytes: int = 2 * 1024 * 1024) -> Optional[str]:
        """
        将图片文件编码为base64字符串，支持自动压缩
        
        Args:
            image_path: 图片文件路径
            max_size_bytes: 单张图片最大字节数（默认2MB）
            
        Returns:
            base64编码的字符串，失败返回None
        """
        try:
            file_size = os.path.getsize(image_path)
            
            # 如果文件较小，直接读取
            if file_size <= max_size_bytes:
                with open(image_path, 'rb') as f:
                    return base64.b64encode(f.read()).decode('utf-8')
            
            # 文件过大，需要压缩
            if not PIL_AVAILABLE:
                logger.warning(f"Pillow未安装，无法压缩大图片: {image_path}")
                with open(image_path, 'rb') as f:
                    return base64.b64encode(f.read()).decode('utf-8')
            
            logger.info(f"图片大小 {file_size / 1024 / 1024:.2f}MB 超过限制，进行压缩: {image_path}")
            img = PILImage.open(image_path)
            
            # 缩小到 1024x1024 以内（保持比例）
            img.thumbnail((1024, 1024), PILImage.LANCZOS)
            
            buffer = io.BytesIO()
            # 使用原始格式保存，如果没有则使用PNG
            save_format = img.format or 'PNG'
            if save_format.upper() not in ('PNG', 'JPEG', 'GIF', 'WEBP'):
                save_format = 'PNG'
            
            img.save(buffer, format=save_format)
            compressed_data = buffer.getvalue()
            
            logger.info(f"图片压缩完成: {file_size / 1024 / 1024:.2f}MB -> {len(compressed_data) / 1024 / 1024:.2f}MB")
            return base64.b64encode(compressed_data).decode('utf-8')
            
        except Exception as e:
            logger.error(f"图片base64编码失败: {e}")
            return None
    
    def _build_analysis_prompt(self, content: str) -> str:
        """构建分析Prompt"""
        return f"""请分析以下游戏策划文档,提取所有关键信息用于生成测试用例。

策划文档内容:
{content}

请以JSON格式返回分析结果,必须包含以下字段:

{{
  "features": [
    {{
      "name": "功能名称",
      "description": "功能描述",
      "type": "功能类型(核心功能/辅助功能/系统功能)"
    }}
  ],
  "business_rules": [
    {{
      "rule": "规则描述",
      "condition": "触发条件",
      "action": "执行动作"
    }}
  ],
  "edge_cases": [
    {{
      "scenario": "边界场景描述",
      "input": "输入条件",
      "expected": "预期行为"
    }}
  ],
  "exception_scenarios": [
    {{
      "scenario": "异常场景描述",
      "cause": "触发原因",
      "impact": "影响范围"
    }}
  ],
  "user_flows": [
    {{
      "flow_name": "流程名称",
      "steps": ["步骤1", "步骤2", "..."]
    }}
  ],
  "data_requirements": [
    {{
      "data_type": "数据类型",
      "constraints": "约束条件",
      "validation_rules": "验证规则"
    }}
  ],
  "integration_points": [
    {{
      "component": "组件名称",
      "integration_type": "集成类型",
      "risk_level": "风险等级(高/中/低)"
    }}
  ]
}}

要求:
1. 功能点要覆盖文档中描述的所有功能
2. 业务规则要准确反映策划案中的逻辑
3. 边界条件要考虑各种极端情况
4. 异常场景要考虑系统可能出现的错误
5. 用户流程要完整清晰
6. 数据要求要明确验证规则
7. 集成点要识别潜在的兼容性风险

请确保返回的是有效的JSON格式。"""
