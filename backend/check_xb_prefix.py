#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""检查XB前缀"""

import sqlite3
import os

db_path = os.path.join(os.path.dirname(__file__), 'testcase_generator.db')
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("前10个测试用例编号:")
cursor.execute('SELECT tc_id FROM testcases WHERE document_id = 1 ORDER BY tc_id LIMIT 10')
for row in cursor.fetchall():
    tc_id = row[0]
    prefix = tc_id.split('-')[0] if tc_id and '-' in tc_id else 'N/A'
    print(f'  {tc_id} -> 前缀: {prefix}')

# 检查是否所有都是XB前缀
cursor.execute("SELECT COUNT(*) FROM testcases WHERE document_id = 1 AND tc_id LIKE 'XB-%'")
xb_count = cursor.fetchone()[0]
cursor.execute("SELECT COUNT(*) FROM testcases WHERE document_id = 1")
total = cursor.fetchone()[0]

print(f'\nXB前缀用例: {xb_count}/{total} ({xb_count/total*100:.1f}%)')

if xb_count == total:
    print('✅ 所有用例都使用XB前缀')
else:
    print('⚠️ 部分用例未使用XB前缀')
    cursor.execute("SELECT tc_id FROM testcases WHERE document_id = 1 AND tc_id NOT LIKE 'XB-%'")
    for row in cursor.fetchall():
        print(f'  非XB前缀: {row[0]}')

conn.close()
