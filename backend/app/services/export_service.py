from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
import json
from typing import List, Dict
from io import BytesIO
from loguru import logger


class ExportService:
    """测试用例导出服务"""
    
    @staticmethod
    def export_to_excel(testcases: List[Dict], project_name: str) -> bytes:
        """
        导出测试用例到Excel
        
        Args:
            testcases: 测试用例列表
            project_name: 项目名称
            
        Returns:
            Excel文件的字节流
        """
        try:
            wb = Workbook()
            
            # 创建不同sheet按分类
            categories = {}
            for tc in testcases:
                category = tc.get('category', 'functional')
                if category not in categories:
                    categories[category] = []
                categories[category].append(tc)
            
            # 为每个分类创建sheet
            for category, tcs in categories.items():
                ws = wb.create_sheet(title=ExportService._get_category_name(category))
                ExportService._write_testcases_to_sheet(ws, tcs)
            
            # 删除默认的第一个sheet
            if 'Sheet' in wb.sheetnames:
                del wb['Sheet']
            
            # 保存到字节流
            output = BytesIO()
            wb.save(output)
            output.seek(0)
            
            logger.info(f"Excel导出成功: {len(testcases)} 个测试用例")
            return output.getvalue()
            
        except Exception as e:
            logger.error(f"Excel导出失败: {e}")
            raise
    
    @staticmethod
    def _write_testcases_to_sheet(ws, testcases: List[Dict]):
        """写入测试用例到sheet"""
        
        # 设置表头样式
        header_font = Font(bold=True, color="FFFFFF", size=12)
        header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        header_alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        
        # 表头 - 使用标准中文列名
        headers = [
            "用例ID", "用例名称", "前置条件", "测试步骤", "预期结果", "优先级", "测试类型"
        ]
        
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_alignment
        
        # 写入数据 - 按照标准列顺序
        for row_idx, tc in enumerate(testcases, 2):
            # 用例ID
            ws.cell(row=row_idx, column=1, value=tc.get('tc_id', ''))
            
            # 用例名称
            ws.cell(row=row_idx, column=2, value=tc.get('name', ''))
            
            # 前置条件
            ws.cell(row=row_idx, column=3, value=tc.get('precondition', ''))
            
            # 测试步骤
            steps = tc.get('steps', '')
            ws.cell(row=row_idx, column=4, value=steps)
            
            # 预期结果
            ws.cell(row=row_idx, column=5, value=tc.get('expected_result', ''))
            
            # 优先级
            priority = tc.get('priority', 'P1')
            ws.cell(row=row_idx, column=6, value=priority)
            # 根据优先级设置颜色
            if priority == 'P0':
                ws.cell(row=row_idx, column=6).fill = PatternFill(start_color="FF0000", end_color="FF0000", fill_type="solid")
                ws.cell(row=row_idx, column=6).font = Font(color="FFFFFF", bold=True)
            elif priority == 'P1':
                ws.cell(row=row_idx, column=6).fill = PatternFill(start_color="FFA500", end_color="FFA500", fill_type="solid")
            
            # 测试类型
            ws.cell(row=row_idx, column=7, value=tc.get('test_type', ''))
            
            # 设置单元格对齐和自动换行
            for col in range(1, 8):
                cell = ws.cell(row=row_idx, column=col)
                cell.alignment = Alignment(vertical="top", wrap_text=True)
        
        # 设置列宽 - 按照标准7列调整
        ws.column_dimensions['A'].width = 12  # 用例ID
        ws.column_dimensions['B'].width = 35  # 用例名称
        ws.column_dimensions['C'].width = 30  # 前置条件
        ws.column_dimensions['D'].width = 50  # 测试步骤
        ws.column_dimensions['E'].width = 40  # 预期结果
        ws.column_dimensions['F'].width = 10  # 优先级
        ws.column_dimensions['G'].width = 15  # 测试类型
    
    @staticmethod
    def export_to_json(testcases: List[Dict]) -> bytes:
        """
        导出测试用例到JSON
        
        Args:
            testcases: 测试用例列表
            
        Returns:
            JSON文件的字节流
        """
        try:
            json_data = json.dumps(testcases, ensure_ascii=False, indent=2)
            logger.info(f"JSON导出成功: {len(testcases)} 个测试用例")
            return json_data.encode('utf-8')
            
        except Exception as e:
            logger.error(f"JSON导出失败: {e}")
            raise
    
    @staticmethod
    def export_to_html(testcases: List[Dict], project_name: str) -> str:
        """
        导出测试用例到HTML报告
        
        Args:
            testcases: 测试用例列表
            project_name: 项目名称
            
        Returns:
            HTML内容
        """
        try:
            html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>{project_name} - 测试用例报告</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        h1 {{ color: #333; }}
        table {{ border-collapse: collapse; width: 100%; margin-top: 20px; }}
        th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; vertical-align: top; }}
        th {{ background-color: #4472C4; color: white; }}
        tr:nth-child(even) {{ background-color: #f2f2f2; }}
        .priority-P0 {{ background-color: #ff0000; color: white; font-weight: bold; }}
        .priority-P1 {{ background-color: #ffa500; }}
        .priority-P2 {{ background-color: #ffff00; }}
        .priority-P3 {{ background-color: #90ee90; }}
        .stats {{ margin: 20px 0; padding: 15px; background-color: #f9f9f9; border-radius: 5px; }}
    </style>
</head>
<body>
    <h1>{project_name} - 测试用例报告</h1>
    
    <div class="stats">
        <h2>统计信息</h2>
        <p>总测试用例数: {len(testcases)}</p>
        <p>P0优先级: {len([tc for tc in testcases if tc.get('priority') == 'P0'])}</p>
        <p>P1优先级: {len([tc for tc in testcases if tc.get('priority') == 'P1'])}</p>
        <p>P2优先级: {len([tc for tc in testcases if tc.get('priority') == 'P2'])}</p>
        <p>P3优先级: {len([tc for tc in testcases if tc.get('priority') == 'P3'])}</p>
    </div>
    
    <h2>测试用例列表</h2>
    <table>
        <thead>
            <tr>
                <th>用例ID</th>
                <th>用例名称</th>
                <th>前置条件</th>
                <th>测试步骤</th>
                <th>预期结果</th>
                <th>优先级</th>
                <th>测试类型</th>
            </tr>
        </thead>
        <tbody>
"""
            
            for tc in testcases:
                steps = tc.get('steps', '')
                # 处理步骤格式，将换行符转换为<br>
                steps_text = steps.replace('\n', '<br>') if isinstance(steps, str) else steps
                
                html += f"""
            <tr>
                <td>{tc.get('tc_id', '')}</td>
                <td>{tc.get('name', '')}</td>
                <td>{tc.get('precondition', '')}</td>
                <td>{steps_text}</td>
                <td>{tc.get('expected_result', '')}</td>
                <td class="priority-{tc.get('priority', 'P1')}">{tc.get('priority', 'P1')}</td>
                <td>{tc.get('test_type', '')}</td>
            </tr>
"""
            
            html += """
        </tbody>
    </table>
</body>
</html>
"""
            
            logger.info(f"HTML导出成功: {len(testcases)} 个测试用例")
            return html
            
        except Exception as e:
            logger.error(f"HTML导出失败: {e}")
            raise
    
    @staticmethod
    def _get_category_name(category: str) -> str:
        """获取分类的中文名称"""
        category_map = {
            'functional': '功能性测试',
            'compatibility': '兼容性测试',
            'performance': '性能测试',
            'security': '安全性测试',
            'usability': '易用性测试'
        }
        return category_map.get(category, category)
