from PyPDF2 import PdfReader
import pdfplumber
from loguru import logger


class PDFParser:
    """PDF文档解析器"""
    
    @staticmethod
    def parse(file_path: str, use_pdfplumber: bool = True) -> str:
        """
        解析PDF文档,提取文本内容
        
        Args:
            file_path: PDF文件路径
            use_pdfplumber: 是否使用pdfplumber(默认True,效果更好)
            
        Returns:
            提取的文本内容
        """
        try:
            if use_pdfplumber:
                return PDFParser._parse_with_pdfplumber(file_path)
            else:
                return PDFParser._parse_with_pypdf2(file_path)
                
        except Exception as e:
            logger.error(f"PDF文档解析失败: {e}")
            raise Exception(f"PDF文档解析失败: {str(e)}")
    
    @staticmethod
    def _parse_with_pdfplumber(file_path: str) -> str:
        """使用pdfplumber解析PDF"""
        full_text = []
        
        with pdfplumber.open(file_path) as pdf:
            for i, page in enumerate(pdf.pages):
                text = page.extract_text()
                if text:
                    full_text.append(f"\n--- 第{i+1}页 ---\n")
                    full_text.append(text)
                
                # 提取表格
                tables = page.extract_tables()
                for table in tables:
                    full_text.append("\n[表格开始]")
                    for row in table:
                        row_text = " | ".join(str(cell) if cell else "" for cell in row)
                        full_text.append(row_text)
                    full_text.append("[表格结束]\n")
        
        return "\n".join(full_text)
    
    @staticmethod
    def _parse_with_pypdf2(file_path: str) -> str:
        """使用PyPDF2解析PDF"""
        reader = PdfReader(file_path)
        full_text = []
        
        for i, page in enumerate(reader.pages):
            text = page.extract_text()
            if text:
                full_text.append(f"\n--- 第{i+1}页 ---\n")
                full_text.append(text)
        
        return "\n".join(full_text)
