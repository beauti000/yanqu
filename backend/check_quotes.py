#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""检查测试用例引号格式"""

import sqlite3
import os

db_path = os.path.join(os.path.dirname(__file__), 'testcase_generator.db')
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

cursor.execute('SELECT tc_id, precondition, expected_result FROM testcases WHERE document_id = 1')

eng_dq = chr(34)  # "
eng_sq = chr(39)  # '

issues = []
for row in cursor.fetchall():
    tc_id, prec, exp = row[0], row[1] or '', row[2] or ''
    if eng_dq in prec or eng_sq in prec or eng_dq in exp or eng_sq in exp:
        issues.append(tc_id)

print(f"包含英文引号的测试用例: {len(issues)} 个")
print(f"通过率: {(1 - len(issues)/34)*100:.1f}%")
print()

if issues:
    print("问题用例列表:")
    for tc_id in issues[:10]:
        print(f"  {tc_id}")

conn.close()
