#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""修复测试用例表中的test_type字段值"""

import sqlite3
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

db_path = os.path.join(os.path.dirname(__file__), 'testcase_generator.db')
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("=" * 60)
print("修复测试用例表中的test_type字段值")
print("=" * 60)

# 查看当前test_type值
cursor.execute('SELECT DISTINCT test_type FROM testcases')
old_values = [row[0] for row in cursor.fetchall()]
print(f"\n修改前的值: {old_values}")

# 定义映射规则：将旧值映射到新值
type_mapping = {
    '边界测试': '配置测试',
    'FUNCTIONAL': '功能测试',
    'LOGIC': '逻辑测试',
    'CONFIG': '配置测试',
    'EXCEPTION': '异常测试',
    'PERFORMANCE': '性能测试',
    'UI': 'UI测试',
}

# 执行更新
updated_count = 0
for old_val, new_val in type_mapping.items():
    cursor.execute(
        "UPDATE testcases SET test_type = ? WHERE test_type = ?",
        (new_val, old_val)
    )
    if cursor.rowcount > 0:
        print(f"  {old_val} -> {new_val}: 更新 {cursor.rowcount} 条")
        updated_count += cursor.rowcount

# 确认修改
cursor.execute('SELECT DISTINCT test_type FROM testcases')
new_values = [row[0] for row in cursor.fetchall()]
print(f"\n修改后的值: {new_values}")

conn.commit()
conn.close()

print(f"\n总计更新: {updated_count} 条记录")
print("数据库更新完成")
