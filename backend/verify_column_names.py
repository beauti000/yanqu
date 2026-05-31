#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""验证测试用例导出列名一致性"""

# 定义标准列名（7个字段）
STANDARD_COLUMNS = [
    "用例ID",
    "用例名称", 
    "前置条件",
    "测试步骤",
    "预期结果",
    "优先级",
    "测试类型"
]

print("=" * 80)
print("测试用例标准列名验证")
print("=" * 80)
print()

print("标准列名（7个字段）：")
for i, col in enumerate(STANDARD_COLUMNS, 1):
    print(f"  {i}. {col}")
print()

# 验证export_service.py中的Excel导出
print("-" * 80)
print("1. Excel导出列名检查 (export_service.py)")
print("-" * 80)

with open('app/services/export_service.py', 'r', encoding='utf-8') as f:
    content = f.read()
    
# 查找headers定义
import re
headers_match = re.search(r'headers = \[([^\]]+)\]', content)
if headers_match:
    headers_str = headers_match.group(1)
    # 提取引号内的内容
    excel_headers = re.findall(r'"([^"]+)"', headers_str)
    print(f"Excel表头: {excel_headers}")
    
    # 对比标准列名
    match_count = sum(1 for h in excel_headers if h in STANDARD_COLUMNS)
    print(f"匹配度: {match_count}/{len(STANDARD_COLUMNS)} ({match_count/len(STANDARD_COLUMNS)*100:.1f}%)")
    
    if excel_headers == STANDARD_COLUMNS:
        print("✅ Excel导出列名与标准完全一致")
    else:
        print("⚠️ Excel导出列名与标准有差异")
        print(f"  标准: {STANDARD_COLUMNS}")
        print(f"  实际: {excel_headers}")
print()

# 验证HTML导出
print("-" * 80)
print("2. HTML导出列名检查 (export_service.py)")
print("-" * 80)

# 查找HTML表头
html_headers_match = re.findall(r'<th>([^<]+)</th>', content)
# 找到第二个table的表头（测试用例列表）
if len(html_headers_match) >= 7:
    # 取最后7个th（测试用例列表的表头）
    html_headers = html_headers_match[-7:]
    print(f"HTML表头: {html_headers}")
    
    match_count = sum(1 for h in html_headers if h in STANDARD_COLUMNS)
    print(f"匹配度: {match_count}/{len(STANDARD_COLUMNS)} ({match_count/len(STANDARD_COLUMNS)*100:.1f}%)")
    
    if html_headers == STANDARD_COLUMNS:
        print("✅ HTML导出列名与标准完全一致")
    else:
        print("⚠️ HTML导出列名与标准有差异")
        print(f"  标准: {STANDARD_COLUMNS}")
        print(f"  实际: {html_headers}")
print()

# 验证前端代码
print("-" * 80)
print("3. 前端表格列名检查 (app.js)")
print("-" * 80)

with open('../frontend/app.js', 'r', encoding='utf-8') as f:
    frontend_content = f.read()

# 查找测试用例管理组件中的表头（TestCaseManager组件）
# 找到"测试用例 - {project.name}"之后的表头
testcase_section = re.search(r'测试用例 - \{project\.name\}.*?</thead>', frontend_content, re.DOTALL)
if testcase_section:
    section_content = testcase_section.group(0)
    # 在该部分中查找th
    frontend_headers_match = re.findall(r'<th>([^<]+)</th>', section_content)
    if frontend_headers_match:
        print(f"前端测试用例表头: {frontend_headers_match}")
        
        # 排除"操作"列进行对比
        frontend_data_headers = [h for h in frontend_headers_match if h != "操作"]
        match_count = sum(1 for h in frontend_data_headers if h in STANDARD_COLUMNS)
        print(f"数据列匹配度: {match_count}/{len(STANDARD_COLUMNS)} ({match_count/len(STANDARD_COLUMNS)*100:.1f}%)")
        
        if frontend_data_headers == STANDARD_COLUMNS:
            print("✅ 前端表格列名与标准完全一致")
        else:
            print("⚠️ 前端表格列名与标准有差异")
            print(f"  标准: {STANDARD_COLUMNS}")
            print(f"  实际: {frontend_data_headers}")
    else:
        print("⚠️ 未找到前端测试用例表头")
else:
    print("⚠️ 未找到测试用例管理组件")
print()

# 总结
print("=" * 80)
print("验证总结")
print("=" * 80)
print()
print("标准列名顺序：")
for i, col in enumerate(STANDARD_COLUMNS, 1):
    print(f"  {i}. {col}")
print()
print("所有导出格式（Excel、HTML、前端表格）应使用以上相同的列名和顺序。")
print("=" * 80)
