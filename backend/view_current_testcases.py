#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""查看当前测试用例"""

import sqlite3
import os

db_path = os.path.join(os.path.dirname(__file__), 'testcase_generator.db')
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("=" * 100)
print("当前数据库中的测试用例（前10条）")
print("=" * 100)
print()

cursor.execute('''
    SELECT tc_id, name, priority, test_type, precondition, steps, expected_result 
    FROM testcases 
    WHERE document_id = 1 
    LIMIT 10
''')

for idx, row in enumerate(cursor.fetchall(), 1):
    tc_id, name, priority, test_type, precondition, steps, expected_result = row
    
    print(f"【用例 {idx}】")
    print(f"  编号: {tc_id}")
    print(f"  名称: {name}")
    print(f"  优先级: {priority}")
    print(f"  类型: {test_type}")
    print(f"  前置条件: {precondition[:60] if precondition else '无'}...")
    print(f"  步骤: {steps[:60] if steps else '无'}...")
    print(f"  预期结果: {expected_result[:60] if expected_result else '无'}...")
    print()

# 统计
cursor.execute('SELECT COUNT(*) FROM testcases WHERE document_id = 1')
total = cursor.fetchone()[0]
print(f"总计: {total} 个测试用例")

conn.close()
