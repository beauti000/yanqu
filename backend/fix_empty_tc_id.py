#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""修复tc_id为空的记录"""

import sqlite3
import os

db_path = os.path.join(os.path.dirname(__file__), 'testcase_generator.db')
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# 查找tc_id为空的记录
cursor.execute("SELECT id, tc_id, name FROM testcases WHERE tc_id IS NULL OR tc_id = ''")
empty_records = cursor.fetchall()

if empty_records:
    print(f'发现 {len(empty_records)} 条tc_id为空的记录:')
    for row in empty_records:
        print(f'  ID={row[0]}, tc_id="{row[1]}", name={row[2]}')
    
    # 删除这些记录
    cursor.execute("DELETE FROM testcases WHERE tc_id IS NULL OR tc_id = ''")
    conn.commit()
    print(f'已删除 {cursor.rowcount} 条记录')
else:
    print('没有发现tc_id为空的记录')

# 显示当前统计
cursor.execute("SELECT COUNT(*) FROM testcases WHERE document_id = 1")
count = cursor.fetchone()[0]
print(f'\n当前文档1的测试用例总数: {count}')

conn.close()
