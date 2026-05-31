#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""验证优化效果"""

import sqlite3
import os

db_path = os.path.join(os.path.dirname(__file__), 'testcase_generator.db')
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

cursor.execute('''
    SELECT tc_id, name, precondition, steps, expected_result, priority, test_type 
    FROM testcases 
    WHERE document_id = 1 
    ORDER BY tc_id
''')

testcases = cursor.fetchall()
conn.close()

def check_quote_format(text):
    """检查引号格式，返回是否全部使用中文引号"""
    if not text:
        return True
    # 检查是否包含英文单引号 (') 或英文双引号 (")
    # 英文双引号: " (U+0022)
    # 英文单引号: ' (U+0027)
    english_double_quote = chr(34)   # "
    english_single_quote = chr(39)   # '
    
    if english_single_quote in text or english_double_quote in text:
        return False
    return True

def check_bracket_format(text):
    """检查括号格式"""
    if not text:
        return True
    # 检查是否包含英文方括号
    if '[' in text or ']' in text:
        return False
    return True

def check_specificity(text, min_length=10):
    """检查具体性"""
    if not text:
        return False
    # 检查长度
    if len(text) < min_length:
        return False
    # 检查是否包含具体数值或状态词
    specific_keywords = ['显示', '获得', '提示', '成功', '失败', '数量', '积分', '星级', '奖励', '自动', '依次']
    return any(kw in text for kw in specific_keywords)

def check_name_uniqueness(names):
    """检查名称多样性，计算相似度"""
    from difflib import SequenceMatcher
    
    similar_count = 0
    total_pairs = 0
    
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            similarity = SequenceMatcher(None, names[i], names[j]).ratio()
            if similarity > 0.6:  # 相似度超过60%
                similar_count += 1
            total_pairs += 1
    
    if total_pairs == 0:
        return 100.0
    
    uniqueness = (1 - similar_count / total_pairs) * 100
    return uniqueness

print("=" * 80)
print("测试用例优化效果验证")
print("=" * 80)
print()

# 统计
quote_pass = 0
bracket_pass = 0
prec_pass = 0
exp_pass = 0
names = []

for tc in testcases:
    tc_id, name, prec, steps, exp, priority, test_type = tc
    names.append(name)
    
    # 检查引号
    if check_quote_format(name) and check_quote_format(prec) and check_quote_format(exp):
        quote_pass += 1
    else:
        print(f"⚠️  {tc_id} 引号格式不正确")
    
    # 检查括号
    if check_bracket_format(name) and check_bracket_format(prec) and check_bracket_format(exp):
        bracket_pass += 1
    else:
        print(f"⚠️  {tc_id} 括号格式不正确")
    
    # 检查前置条件具体性
    if check_specificity(prec):
        prec_pass += 1
    
    # 检查预期结果具体性
    if check_specificity(exp):
        exp_pass += 1

total = len(testcases)

print()
print("-" * 80)
print("验证结果")
print("-" * 80)
print()

print(f"总测试用例数: {total}")
print()
print(f"✅ 引号格式通过率: {quote_pass}/{total} ({quote_pass/total*100:.1f}%)")
print(f"✅ 括号格式通过率: {bracket_pass}/{total} ({bracket_pass/total*100:.1f}%)")
print(f"✅ 前置条件具体性: {prec_pass}/{total} ({prec_pass/total*100:.1f}%)")
print(f"✅ 预期结果具体性: {exp_pass}/{total} ({exp_pass/total*100:.1f}%)")

# 检查名称多样性
uniqueness = check_name_uniqueness(names)
print(f"✅ 用例名称多样性: {uniqueness:.1f}%")

print()
print("=" * 80)

# 总体评分
total_score = (quote_pass + bracket_pass + prec_pass + exp_pass) / (total * 4) * 100
print(f"总体优化评分: {total_score:.1f}%")

if total_score >= 90:
    print("🎉 优秀！优化效果良好")
elif total_score >= 75:
    print("✅ 良好！优化效果符合预期")
elif total_score >= 60:
    print("⚠️ 一般！需要继续优化")
else:
    print("❌ 较差！需要重新优化")

print("=" * 80)
