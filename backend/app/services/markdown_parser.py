import markdown
from bs4 import BeautifulSoup
from loguru import logger


class MarkdownParser:
    """Markdown文档解析器"""
    
    @staticmethod
    def parse(file_path: str) -> str:
        """
        解析Markdown文档,提取文本内容
        
        Args:
            file_path: Markdown文件路径
            
        Returns:
            提取的文本内容
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                md_content = f.read()
            
            # 直接返回原始Markdown内容(保留格式供LLM分析)
            return md_content
            
        except Exception as e:
            logger.error(f"Markdown文档解析失败: {e}")
            raise Exception(f"Markdown文档解析失败: {str(e)}")
    
    @staticmethod
    def parse_to_html(file_path: str) -> str:
        """
        解析Markdown并转换为HTML
        
        Args:
            file_path: Markdown文件路径
            
        Returns:
            HTML内容
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                md_content = f.read()
            
            html = markdown.markdown(md_content)
            return html
            
        except Exception as e:
            logger.error(f"Markdown转HTML失败: {e}")
            raise Exception(f"Markdown转HTML失败: {str(e)}")
