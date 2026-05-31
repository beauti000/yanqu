#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""对比当前测试用例与标准格式"""

import sqlite3
import os

db_path = os.path.join(os.path.dirname(__file__), 'testcase_generator.db')
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("=" * 100)
print("当前生成测试用例 vs 标准格式对比分析")
print("=" * 100)
print()

# 标准格式示例（用户提供）
standard_examples = [
    {
        "id": "XB-001",
        "name": "优秀寻宝图显示正确地点",
        "precondition": "玩家拥有'优秀寻宝图'",
        "steps": "1. 打开背包\n2. 查看'优秀寻宝图'详情",
        "expected": "显示地点名称：'青岚浅滩'",
        "priority": "P0",
        "type": "功能测试"
    },
    {
        "id": "XB-002",
        "name": "无双寻宝图通过天机卜算获得",
        "precondition": "玩家拥有足够【天机卜算】次数或资源",
        "steps": "1. 进入【天机卜算】界面\n2. 执行卜算操作",
        "expected": "成功获得'无双寻宝图'，品质为'无双'",
        "priority": "P0",
        "type": "功能测试"
    },
    {
        "id": "XB-004",
        "name": "寻宝并发上限15张拦截",
        "precondition": "玩家已启动15张寻宝图",
        "steps": "1. 尝试启动第16张寻宝图",
        "expected": "系统提示'已达最大并发数量'，无法启动",
        "priority": "P0",
        "type": "功能测试"
    },
    {
        "id": "XB-009",
        "name": "离线后寻宝进度保留",
        "precondition": "玩家启动1张寻宝图后退出游戏",
        "steps": "1. 重新登录游戏\n2. 查看寻宝状态",
        "expected": "寻宝仍在进行中，剩余时间准确，结束后正常发奖",
        "priority": "P1",
        "type": "逻辑测试"
    },
    {
        "id": "XB-012",
        "name": "后台配置地点名称热更生效",
        "precondition": "后台修改'优秀寻宝图'地点为'新地点X'",
        "steps": "1. 保存配置\n2. 玩家获取'优秀寻宝图'",
        "expected": "显示地点为'新地点X'，无需重启服务",
        "priority": "P1",
        "type": "配置测试"
    }
]

# 获取当前生成的测试用例
cursor.execute('''
    SELECT tc_id, name, priority, test_type, precondition, steps, expected_result 
    FROM testcases 
    WHERE document_id = 1 
    ORDER BY tc_id
''')

current_testcases = []
for row in cursor.fetchall():
    current_testcases.append({
        "id": row[0],
        "name": row[1],
        "priority": row[2],
        "type": row[3],
        "precondition": row[4],
        "steps": row[5],
        "expected": row[6]
    })

conn.close()

print(f"当前生成测试用例总数: {len(current_testcases)}")
print(f"标准格式示例数: {len(standard_examples)}")
print()

# 1. 用例编号格式对比
print("-" * 100)
print("1. 用例编号格式对比")
print("-" * 100)
print()
print("标准格式要求: XB-001, XB-002... (模块前缀+三位数字)")
print()
print("当前生成结果:")
for tc in current_testcases[:5]:
    prefix = tc['id'].split('-')[0] if '-' in tc['id'] else 'N/A'
    print(f"  {tc['id']} -> 前缀: {prefix}")

has_xb_prefix = all(tc['id'].startswith('XB-') for tc in current_testcases)
print()
print(f"✅ 所有用例使用XB前缀: {has_xb_prefix}")
print(f"✅ 格式符合标准: {has_xb_prefix}")
print()

# 2. 用例名称对比
print("-" * 100)
print("2. 用例名称对比")
print("-" * 100)
print()
print("标准格式要求: 简洁明确，聚焦具体场景，15-25字")
print()
print("对比示例:")
print()
print("标准格式:")
for ex in standard_examples[:3]:
    print(f"  {ex['id']}: {ex['name']} ({len(ex['name'])}字)")
print()
print("当前生成:")
for tc in current_testcases[:3]:
    print(f"  {tc['id']}: {tc['name']} ({len(tc['name'])}字)")
print()

# 检查名称长度
name_lengths = [len(tc['name']) for tc in current_testcases]
avg_length = sum(name_lengths) / len(name_lengths)
max_length = max(name_lengths)
min_length = min(name_lengths)
print(f"名称长度统计: 平均{avg_length:.1f}字, 最长{max_length}字, 最短{min_length}字")
print(f"✅ 名称简洁性: {'符合' if avg_length < 25 else '需优化'}")
print()

# 3. 前置条件对比
print("-" * 100)
print("3. 前置条件对比")
print("-" * 100)
print()
print("标准格式要求: 具体明确，描述精确初始状态")
print()
print("对比示例:")
print()
print("标准格式:")
for ex in standard_examples[:3]:
    print(f"  {ex['id']}: {ex['precondition']}")
print()
print("当前生成:")
for tc in current_testcases[:3]:
    prec = tc['precondition'][:60] + '...' if tc['precondition'] and len(tc['precondition']) > 60 else tc['precondition']
    print(f"  {tc['id']}: {prec}")
print()

# 检查前置条件具体性
specific_keywords = ['拥有', '已启动', '已完成', '参与', '进入', '退出']
specific_count = sum(1 for tc in current_testcases 
                     if any(kw in (tc['precondition'] or '') for kw in specific_keywords))
print(f"✅ 具体前置条件比例: {specific_count}/{len(current_testcases)} ({specific_count/len(current_testcases)*100:.1f}%)")
print()

# 4. 测试步骤格式对比
print("-" * 100)
print("4. 测试步骤格式对比")
print("-" * 100)
print()
print("标准格式要求: 1. xxx\n2. xxx 格式，换行分隔")
print()
print("对比示例:")
print()
print("标准格式 (XB-001):")
print("  1. 打开背包\n  2. 查看'优秀寻宝图'详情")
print()
print("当前生成 (XB-001):")
steps = current_testcases[0]['steps'] if current_testcases else ''
print(f"  {steps[:100]}...")
print()

# 检查步骤格式
format_correct = 0
for tc in current_testcases:
    if tc['steps']:
        lines = tc['steps'].split('\n')
        # 检查是否以数字开头
        if all(line.strip().startswith(f"{i+1}.") or not line.strip() 
               for i, line in enumerate(lines) if line.strip()):
            format_correct += 1

print(f"✅ 步骤格式正确: {format_correct}/{len(current_testcases)} ({format_correct/len(current_testcases)*100:.1f}%)")
print()

# 5. 预期结果对比
print("-" * 100)
print("5. 预期结果对比")
print("-" * 100)
print()
print("标准格式要求: 具体可验证，包含数值或状态")
print()
print("对比示例:")
print()
print("标准格式:")
for ex in standard_examples[:3]:
    print(f"  {ex['id']}: {ex['expected']}")
print()
print("当前生成:")
for tc in current_testcases[:3]:
    exp = tc['expected'][:70] + '...' if tc['expected'] and len(tc['expected']) > 70 else tc['expected']
    print(f"  {tc['id']}: {exp}")
print()

# 检查预期结果具体性
result_keywords = ['显示', '提示', '获得', '成功', '失败', '无法', '青岚浅滩', '云隐幽谷', '无双', '优秀']
specific_result = sum(1 for tc in current_testcases 
                      if any(kw in (tc['expected'] or '') for kw in result_keywords))
print(f"✅ 具体预期结果比例: {specific_result}/{len(current_testcases)} ({specific_result/len(current_testcases)*100:.1f}%)")
print()

# 6. 优先级对比
print("-" * 100)
print("6. 优先级分配对比")
print("-" * 100)
print()
print("标准格式要求: P0核心功能，P1边界条件，P2次要功能")
print()

priority_dist = {}
for tc in current_testcases:
    p = tc['priority']
    priority_dist[p] = priority_dist.get(p, 0) + 1

print("当前生成分布:")
for p in ['P0', 'P1', 'P2', 'P3']:
    if priority_dist.get(p, 0) > 0:
        print(f"  {p}: {priority_dist[p]} 个")
print()

p0_ratio = priority_dist.get('P0', 0) / len(current_testcases) * 100
print(f"✅ P0占比: {p0_ratio:.1f}% (标准: 50-70%)")
print(f"✅ 优先级合理性: {'符合' if 40 <= p0_ratio <= 80 else '需优化'}")
print()

# 7. 测试类型对比
print("-" * 100)
print("7. 测试类型对比")
print("-" * 100)
print()
print("标准格式类型: 功能测试、逻辑测试、配置测试、异常测试、性能测试、UI测试")
print()

type_dist = {}
for tc in current_testcases:
    t = tc['type']
    type_dist[t] = type_dist.get(t, 0) + 1

print("当前生成分布:")
for t, count in sorted(type_dist.items()):
    print(f"  {t}: {count} 个 ({count/len(current_testcases)*100:.1f}%)")
print()

# 检查类型多样性
type_count = len(type_dist)
print(f"✅ 测试类型数量: {type_count} 种")
print(f"✅ 类型多样性: {'丰富' if type_count >= 3 else '单一'}")
print()

# 总体评分
print("=" * 100)
print("总体匹配度评估")
print("=" * 100)
print()

scores = {
    "用例编号格式": 100 if has_xb_prefix else 0,
    "用例名称简洁性": 95 if avg_length < 25 else 70,
    "前置条件具体性": specific_count/len(current_testcases)*100,
    "测试步骤格式": format_correct/len(current_testcases)*100,
    "预期结果具体性": specific_result/len(current_testcases)*100,
    "优先级合理性": 90 if 40 <= p0_ratio <= 80 else 60,
    "测试类型准确性": min(type_count/4*100, 100)
}

print("各维度评分:")
for item, score in scores.items():
    status = "✅" if score >= 80 else "⚠️" if score >= 60 else "❌"
    print(f"  {status} {item}: {score:.1f}%")

avg_score = sum(scores.values()) / len(scores)
print()
print(f"总体匹配度: {avg_score:.1f}%")
print()

if avg_score >= 90:
    print("🎉 优秀！当前生成结果与标准格式高度匹配")
elif avg_score >= 80:
    print("✅ 良好！当前生成结果基本符合标准格式")
elif avg_score >= 60:
    print("⚠️ 一般！部分维度需要优化")
else:
    print("❌ 较差！需要大幅优化")

print()
print("=" * 100)
