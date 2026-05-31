"""
Excel文档解析器
支持 .xlsx 和 .xls 格式
支持提取嵌入的图片
"""

import os
import json
import zipfile
import shutil
from io import BytesIO
from openpyxl import load_workbook
from loguru import logger
from typing import List, Dict, Any

try:
    from PIL import Image as PILImage
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False


class ExcelParser:
    """Excel文档解析器"""
    
    @staticmethod
    def parse(file_path: str) -> str:
        """
        解析Excel文档,提取所有工作表的文本内容和图片信息
        
        Args:
            file_path: Excel文件路径
            
        Returns:
            提取的文本内容（包含图片描述）
        """
        try:
            # 确定图片输出目录
            images_dir = os.path.splitext(file_path)[0] + "_images"
            
            # 提取图片（仅xlsx格式支持）
            images_meta = ExcelParser._extract_images(file_path, images_dir)
            
            workbook = load_workbook(file_path, data_only=True)
            full_text = []
            
            # 遍历所有工作表
            for sheet_name in workbook.sheetnames:
                sheet = workbook[sheet_name]
                full_text.append(f"\n{'='*50}")
                full_text.append(f"工作表: {sheet_name}")
                full_text.append(f"{'='*50}\n")
                
                # 提取工作表内容
                sheet_content = ExcelParser._parse_sheet(sheet)
                full_text.append(sheet_content)
                
                # 添加该工作表的图片信息
                sheet_images = images_meta.get(sheet_name, [])
                if sheet_images:
                    full_text.append(f"\n[嵌入图片] (共{len(sheet_images)}张)")
                    for idx, img_info in enumerate(sheet_images, 1):
                        size_info = ""
                        if img_info.get('width') and img_info.get('height'):
                            size_info = f", 尺寸: {img_info['width']}x{img_info['height']}"
                        full_text.append(
                            f"  图片{idx}: {img_info['filename']} "
                            f"(格式: {img_info['format']}{size_info})"
                        )
                        if img_info.get('path'):
                            full_text.append(f"    文件路径: {img_info['path']}")
                
                full_text.append("\n")
            
            workbook.close()
            return "\n".join(full_text)
            
        except Exception as e:
            logger.error(f"Excel文档解析失败: {e}")
            raise Exception(f"Excel文档解析失败: {str(e)}")
    
    @staticmethod
    def _parse_sheet(sheet) -> str:
        """
        解析单个工作表的内容
        
        Args:
            sheet: openpyxl的工作表对象
            
        Returns:
            工作表的文本内容
        """
        rows_text = []
        
        # 获取工作表的维度
        max_row = sheet.max_row
        max_col = sheet.max_column
        
        if max_row == 0 or max_col == 0:
            return "[空工作表]"
        
        # 遍历所有行
        for row_idx, row in enumerate(sheet.iter_rows(min_row=1, max_row=max_row, max_col=max_col), 1):
            row_cells = []
            has_content = False
            
            for cell in row:
                cell_value = ExcelParser._get_cell_value(cell)
                if cell_value:
                    has_content = True
                    row_cells.append(str(cell_value))
                else:
                    row_cells.append("")
            
            # 只添加有内容的行
            if has_content:
                # 使用制表符分隔单元格,保留表格结构
                row_text = " | ".join(cell for cell in row_cells if cell)
                if row_text.strip():
                    rows_text.append(row_text)
        
        return "\n".join(rows_text)
    
    @staticmethod
    def _get_cell_value(cell) -> str:
        """
        获取单元格的值,处理不同类型的数据
        
        Args:
            cell: 单元格对象
            
        Returns:
            单元格的字符串值
        """
        if cell.value is None:
            return ""
        
        # 处理不同类型的值
        if isinstance(cell.value, str):
            return cell.value.strip()
        elif isinstance(cell.value, (int, float)):
            # 如果是整数,不显示小数点
            if isinstance(cell.value, float) and cell.value.is_integer():
                return str(int(cell.value))
            return str(cell.value)
        elif isinstance(cell.value, bool):
            return "是" if cell.value else "否"
        else:
            return str(cell.value).strip()
    
    @staticmethod
    def _extract_images(file_path: str, output_dir: str) -> Dict[str, List[Dict]]:
        """
        提取Excel中的图片并按工作表分组
        
        Args:
            file_path: Excel文件路径
            output_dir: 图片输出目录
            
        Returns:
            按工作表分组的图片元数据字典 {sheet_name: [img_info, ...]}
        """
        images_meta: Dict[str, List[Dict]] = {}
        
        if not file_path.endswith('.xlsx'):
            logger.debug("仅xlsx格式支持图片提取")
            return images_meta
        
        # 清理旧的图片目录
        if os.path.exists(output_dir):
            try:
                shutil.rmtree(output_dir)
            except Exception as e:
                logger.warning(f"清理旧图片目录失败: {e}")
        
        try:
            # 第一步: 从zip中提取所有媒体文件
            media_data: List[Dict[str, Any]] = []
            with zipfile.ZipFile(file_path, 'r') as zf:
                media_files = sorted([
                    f for f in zf.namelist()
                    if f.startswith('xl/media/') and not f.endswith('/')
                ])
                
                for media_path in media_files:
                    data = zf.read(media_path)
                    ext = 'png'
                    width = height = None
                    
                    if PIL_AVAILABLE:
                        try:
                            img = PILImage.open(BytesIO(data))
                            ext = (img.format or 'png').lower()
                            width, height = img.size
                        except Exception:
                            ext = os.path.splitext(media_path)[1].lstrip('.') or 'png'
                    else:
                        ext = os.path.splitext(media_path)[1].lstrip('.') or 'png'
                    
                    media_data.append({
                        'data': data,
                        'original_path': media_path,
                        'format': ext,
                        'width': width,
                        'height': height,
                        'size': len(data)
                    })
            
            if not media_data:
                return images_meta
            
            os.makedirs(output_dir, exist_ok=True)
            
            # 第二步: 用openpyxl建立sheet到图片数量的映射
            wb = load_workbook(file_path, data_only=True)
            sheet_image_counts = []
            
            for sheet_name in wb.sheetnames:
                sheet = wb[sheet_name]
                img_count = 0
                
                # 尝试多种方式获取图片列表
                images_list = []
                if hasattr(sheet, '_images'):
                    images_list = sheet._images
                elif hasattr(sheet, 'images') and hasattr(sheet.images, '_images'):
                    images_list = sheet.images._images
                
                img_count = len(images_list)
                sheet_image_counts.append((sheet_name, img_count))
            
            wb.close()
            
            # 第三步: 按工作表顺序分配图片并保存
            global_idx = 0
            for sheet_name, img_count in sheet_image_counts:
                if img_count == 0:
                    continue
                    
                images_meta[sheet_name] = []
                for local_idx in range(1, img_count + 1):
                    if global_idx >= len(media_data):
                        break
                        
                    media = media_data[global_idx]
                    # 清理工作表名称中的特殊字符，用于文件名
                    safe_sheet_name = "".join(
                        c if c.isalnum() or c in ('_', '-') else '_' for c in sheet_name
                    )
                    filename = f"{safe_sheet_name}_img_{local_idx:03d}.{media['format']}"
                    filepath = os.path.join(output_dir, filename)
                    
                    with open(filepath, 'wb') as f:
                        f.write(media['data'])
                    
                    img_info = {
                        'filename': filename,
                        'path': filepath,
                        'format': media['format'],
                        'size': media['size']
                    }
                    if media['width'] and media['height']:
                        img_info['width'] = media['width']
                        img_info['height'] = media['height']
                    
                    images_meta[sheet_name].append(img_info)
                    global_idx += 1
            
            # 处理未分配的图片
            unassigned_count = len(media_data) - global_idx
            if unassigned_count > 0:
                images_meta['[未分配工作表]'] = []
                for local_idx in range(1, unassigned_count + 1):
                    media = media_data[global_idx]
                    filename = f"unassigned_img_{local_idx:03d}.{media['format']}"
                    filepath = os.path.join(output_dir, filename)
                    
                    with open(filepath, 'wb') as f:
                        f.write(media['data'])
                    
                    img_info = {
                        'filename': filename,
                        'path': filepath,
                        'format': media['format'],
                        'size': media['size']
                    }
                    if media['width'] and media['height']:
                        img_info['width'] = media['width']
                        img_info['height'] = media['height']
                    
                    images_meta['[未分配工作表]'].append(img_info)
                    global_idx += 1
            
            # 保存元数据到sidecar JSON文件
            sidecar_path = file_path + ".images.json"
            with open(sidecar_path, 'w', encoding='utf-8') as f:
                json.dump(images_meta, f, ensure_ascii=False, indent=2)
            
            total_saved = sum(len(v) for v in images_meta.values())
            if total_saved > 0:
                logger.info(f"成功提取 {total_saved} 张图片到 {output_dir}")
            
        except Exception as e:
            logger.warning(f"图片提取过程出错: {e}")
            # 图片提取失败不应阻塞文本解析
        
        return images_meta
    
    @staticmethod
    def parse_with_structure(file_path: str) -> Dict[str, Any]:
        """
        解析Excel并保留结构信息（包含图片）
        
        Args:
            file_path: Excel文件路径
            
        Returns:
            包含结构信息的字典
        """
        try:
            images_dir = os.path.splitext(file_path)[0] + "_images"
            images_meta = ExcelParser._extract_images(file_path, images_dir)
            
            workbook = load_workbook(file_path, data_only=True)
            result = {
                'file_type': 'excel',
                'sheets': []
            }
            
            for sheet_name in workbook.sheetnames:
                sheet = workbook[sheet_name]
                sheet_data = {
                    'name': sheet_name,
                    'row_count': sheet.max_row,
                    'column_count': sheet.max_column,
                    'content': ExcelParser._parse_sheet(sheet),
                    'images': images_meta.get(sheet_name, [])
                }
                result['sheets'].append(sheet_data)
            
            # 添加未分配图片
            if '[未分配工作表]' in images_meta:
                result['unassigned_images'] = images_meta['[未分配工作表]']
            
            workbook.close()
            return result
            
        except Exception as e:
            logger.error(f"Excel结构化解析失败: {e}")
            raise Exception(f"Excel结构化解析失败: {str(e)}")
