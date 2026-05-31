from docx import Document as DocxDocument
from loguru import logger
import re


class DocxParser:
    """Word文档解析器"""
    
    @staticmethod
    def parse(file_path: str) -> str:
        """
        解析Word文档,提取文本内容
        
        Args:
            file_path: Word文件路径
            
        Returns:
            提取的文本内容
        """
        try:
            doc = DocxDocument(file_path)
            full_text = []
            
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    # 保留标题层级信息
                    style = paragraph.style.name if paragraph.style else ""
                    if "Heading" in style or "标题" in style:
                        level = re.findall(r'\d+', style)
                        if level:
                            prefix = "#" * int(level[0]) + " "
                            full_text.append(f"{prefix}{paragraph.text}")
                        else:
                            full_text.append(f"# {paragraph.text}")
                    else:
                        full_text.append(paragraph.text)
            
            # 提取表格内容
            for table in doc.tables:
                full_text.append("\n[表格开始]")
                for row in table.rows:
                    row_text = " | ".join(cell.text for cell in row.cells)
                    full_text.append(row_text)
                full_text.append("[表格结束]\n")
            
            return "\n".join(full_text)
            
        except Exception as e:
            logger.error(f"Word文档解析失败: {e}")
            raise Exception(f"Word文档解析失败: {str(e)}")
