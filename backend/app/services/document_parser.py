from app.services.docx_parser import DocxParser
from app.services.pdf_parser import PDFParser
from app.services.markdown_parser import MarkdownParser
from app.services.excel_parser import ExcelParser
from loguru import logger
import re


class DocumentParser:
    """统一文档解析服务"""
    
    # 支持的文档类型
    SUPPORTED_TYPES = {
        'docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        'pdf': 'application/pdf',
        'md': 'text/markdown',
        'txt': 'text/plain',
        'xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        'xls': 'application/vnd.ms-excel'
    }
    
    @classmethod
    def parse_document(cls, file_path: str, file_type: str) -> str:
        """
        根据文档类型解析文档
        
        Args:
            file_path: 文件路径
            file_type: 文件类型 (docx, pdf, md, txt, xlsx, xls)
            
        Returns:
            解析后的文本内容
        """
        file_type = file_type.lower()
        
        if file_type == 'docx':
            return DocxParser.parse(file_path)
        elif file_type == 'pdf':
            return PDFParser.parse(file_path)
        elif file_type in ['md', 'markdown']:
            return MarkdownParser.parse(file_path)
        elif file_type == 'txt':
            return cls._parse_txt(file_path)
        elif file_type in ['xlsx', 'xls']:
            return ExcelParser.parse(file_path)
        else:
            raise ValueError(f"不支持的文档类型: {file_type}")
    
    @staticmethod
    def _parse_txt(file_path: str) -> str:
        """解析纯文本文件"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except UnicodeDecodeError:
            # 尝试其他编码
            with open(file_path, 'r', encoding='gbk') as f:
                return f.read()
        except Exception as e:
            logger.error(f"文本文件解析失败: {e}")
            raise Exception(f"文本文件解析失败: {str(e)}")
    
    @classmethod
    def clean_content(cls, text: str, max_length: int = 50000) -> str:
        """
        清洗文本内容
        
        Args:
            text: 原始文本
            max_length: 最大长度（默认50000字符）
            
        Returns:
            清洗后的文本
        """
        # 移除多余的空行
        text = re.sub(r'\n\s*\n', '\n\n', text)
        
        # 移除特殊字符(保留必要的标点符号)
        # text = re.sub(r'[^\w\s\.\,\!\?\:\;\-\(\)\[\]\{\}\#\*\=\+\/\\@]', '', text)
        
        # 限制文本长度(避免超出LLM的token限制)
        if len(text) > max_length:
            logger.warning(f"文本过长({len(text)}字符),将进行截断")
            text = text[:max_length] + "\n...[内容过长已截断]"
        
        return text.strip()
    
    @classmethod
    def split_content(cls, text: str, chunk_size: int = 40000, overlap: int = 2000) -> list[str]:
        """
        智能拆分长文本为多个块
        
        Args:
            text: 原始文本
            chunk_size: 每块最大字符数（默认40000，约10000 tokens）
            overlap: 块之间重叠字符数（默认2000，保持上下文连贯）
            
        Returns:
            文本块列表
        """
        if len(text) <= chunk_size:
            return [text]
        
        chunks = []
        start = 0
        chunk_num = 1
        
        while start < len(text):
            end = start + chunk_size
            
            # 如果不是最后一块，尝试在段落边界分割
            if end < len(text):
                # 优先在双换行（段落）处分割
                search_area = text[end-1000:end]
                paragraph_break = search_area.rfind('\n\n')
                
                if paragraph_break != -1:
                    end = start + (end - 1000) + paragraph_break
                else:
                    # 其次在单换行（行）处分割
                    line_break = text.rfind('\n', start, end)
                    if line_break > start:
                        end = line_break
                    # 否则直接在 chunk_size 处硬分割
            
            chunk = text[start:end].strip()
            if chunk:
                # 添加块编号信息
                total_estimate = (len(text) + chunk_size - overlap - 1) // (chunk_size - overlap) + 1
                header = f"[文档片段 {chunk_num}/{total_estimate}]\n"
                chunks.append(header + chunk)
            
            # 更新起始位置（减去重叠部分）
            start = end - overlap
            chunk_num += 1
        
        logger.info(f"文本拆分完成: {len(chunks)} 个片段，总字符数 {len(text)}")
        return chunks
    
    @classmethod
    def structure_content(cls, text: str) -> dict:
        """
        结构化文本内容,提取关键信息
        
        Args:
            text: 文本内容
            
        Returns:
            结构化的内容字典
        """
        sections = {
            'full_text': text,
            'headings': [],
            'tables': [],
            'lists': []
        }
        
        # 提取标题
        headings = re.findall(r'^(#{1,6})\s+(.+)$', text, re.MULTILINE)
        sections['headings'] = [
            {'level': len(h[0]), 'text': h[1]} 
            for h in headings
        ]
        
        # 提取表格
        tables = re.findall(r'\[表格开始\](.*?)\[表格结束\]', text, re.DOTALL)
        sections['tables'] = tables
        
        # 提取列表
        lists = re.findall(r'^[\s]*[-*+]\s+(.+)$', text, re.MULTILINE)
        sections['lists'] = lists
        
        return sections
