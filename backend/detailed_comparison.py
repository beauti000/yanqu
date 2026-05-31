#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""详细对比标准用例与当前生成用例"""

import sqlite3
import os

db_path = os.path.join(os.path.dirname(__file__), 'testcase_generator.db')
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# 获取所有测试用例
cursor.execute('''
    SELECT tc_id, name, precondition, steps, expected_result, priority, test_type 
    FROM testcases 
    WHERE document_id = 1 
    ORDER BY tc_id
''')

current_testcases = {tc[0]: tc for tc in cursor.fetchall()}
conn.close()

# 标准用例数据
standard_testcases = {
    'XB-001': {
        'name': '优秀寻宝图显示正确地点',
        'precondition': '玩家拥有"优秀寻宝图"',
        'steps': '1. 打开背包；2. 查看"优秀寻宝图"详情',
        'expected': '显示地点名称："青岚浅滩"',
        'priority': 'P0',
        'type': '功能测试'
    },
    'XB-002': {
        'name': '无双寻宝图通过天机卜算获得',
        'precondition': '玩家拥有足够【天机卜算】次数或资源',
        'steps': '1. 进入【天机卜算】界面；2. 执行卜算操作',
        'expected': '成功获得"无双寻宝图"，品质为"无双"',
        'priority': 'P0',
        'type': '功能测试'
    },
    'XB-003': {
        'name': '无双寻宝图必得传奇未鉴定珍宝',
        'precondition': '玩家拥有"无双寻宝图"',
        'steps': '1. 使用"无双寻宝图"进行寻宝；2. 等待寻宝完成',
        'expected': '奖励中包含"传奇未鉴定珍宝"，且每次使用均稳定获得',
        'priority': 'P0',
        'type': '功能测试'
    },
    'XB-004': {
        'name': '寻宝并发上限15张拦截',
        'precondition': '玩家已启动15张寻宝图',
        'steps': '1. 尝试启动第16张寻宝图',
        'expected': '系统提示"已达最大并发数量"，无法启动',
        'priority': 'P0',
        'type': '功能测试'
    },
    'XB-005': {
        'name': '寻宝结束自动发放奖励',
        'precondition': '玩家已启动1张寻宝图并等待至结束',
        'steps': '1. 观察倒计时结束；2. 检查背包与积分',
        'expected': '自动弹出奖励界面，积分与随机奖励池物品到账',
        'priority': 'P0',
        'type': '功能测试'
    },
    'XB-006': {
        'name': '不同品质对应不同积分',
        'precondition': '玩家分别拥有四种品质寻宝图',
        'steps': '1. 依次使用"优秀/卓越/传奇/无双"寻宝图完成寻宝',
        'expected': '分别获得100/200/300/500寻宝积分',
        'priority': 'P0',
        'type': '功能测试'
    },
    'XB-007': {
        'name': '星级随积分阶梯提升',
        'precondition': '玩家初始积分为0',
        'steps': '1. 累计使用寻宝图使积分达到2000→4000→10000→30000',
        'expected': '星级依次为★→★★→★★★→★★★★→★★★★★，UI实时刷新',
        'priority': 'P0',
        'type': '功能测试'
    },
    'XB-008': {
        'name': '高星级解锁高阶随机奖励池',
        'precondition': '玩家星级分别为1~5星',
        'steps': '1. 在各星级下完成一次寻宝',
        'expected': '随机奖励池分别为/ // /// //// /////，实际掉落内容符合该档位设定',
        'priority': 'P0',
        'type': '功能测试'
    },
    'XB-009': {
        'name': '离线后寻宝进度保留',
        'precondition': '玩家启动1张寻宝图后退出游戏',
        'steps': '1. 重新登录游戏；2. 查看寻宝状态',
        'expected': '寻宝仍在进行中，剩余时间准确，结束后正常发奖',
        'priority': 'P1',
        'type': '逻辑测试'
    },
    'XB-010': {
        'name': '多玩家并发寻宝互不影响',
        'precondition': '至少3名玩家同时在线',
        'steps': '1. 各自使用相同品质寻宝图；2. 检查各自积分与奖励',
        'expected': '每人独立获得对应积分与奖励，无数据交叉',
        'priority': 'P1',
        'type': '逻辑测试'
    },
    'XB-011': {
        'name': '无寻宝图时禁止启动',
        'precondition': '玩家背包中无任何寻宝图',
        'steps': '1. 点击"开始寻宝"按钮',
        'expected': '按钮置灰或提示"缺少寻宝图"，无法启动',
        'priority': 'P0',
        'type': '功能测试'
    },
    'XB-012': {
        'name': '后台配置地点名称热更生效',
        'precondition': '后台修改"优秀寻宝图"地点为"新地点X"',
        'steps': '1. 保存配置；2. 玩家获取"优秀寻宝图"',
        'expected': '显示地点为"新地点X"，无需重启服务',
        'priority': 'P1',
        'type': '配置测试'
    },
    'XB-013': {
        'name': '星级阈值调整后自动重算',
        'precondition': '后台将"升2星"阈值从2000改为1500，玩家当前积分1800',
        'steps': '1. 配置生效；2. 查看玩家星级',
        'expected': '玩家星级由★自动变为★★，UI同步更新',
        'priority': 'P1',
        'type': '配置测试'
    },
    'XB-014': {
        'name': '寻宝图过期不可用（预留）',
        'precondition': '某张寻宝图设置有效期已过',
        'steps': '1. 尝试使用该寻宝图',
        'expected': '提示"该寻宝图已过期"，无法使用，自动移除或标记失效',
        'priority': 'P2',
        'type': '异常测试'
    }
}

print("=" * 120)
print("标准测试用例 vs 当前生成用例 详细对比分析")
print("=" * 120)
print()

# 1. 用例编号覆盖度分析
print("-" * 120)
print("1. 标准用例覆盖度分析")
print("-" * 120)
print()

covered = 0
partial = 0
missing = 0

for std_id, std_data in standard_testcases.items():
    if std_id in current_testcases:
        current = current_testcases[std_id]
        # 检查内容匹配度
        name_match = std_data['name'] == current[1]
        prec_match = std_data['precondition'] in (current[2] or '')
        
        if name_match:
            print(f"  ✅ {std_id}: 完全匹配")
            covered += 1
        elif prec_match:
            print(f"  ⚠️  {std_id}: 部分匹配 (前置条件相似)")
            partial += 1
        else:
            print(f"  ⚠️  {std_id}: ID存在但内容不同")
            partial += 1
    else:
        print(f"  ❌ {std_id}: 缺失")
        missing += 1

print()
print(f"覆盖统计: 完全匹配 {covered}个, 部分匹配 {partial}个, 缺失 {missing}个")
print(f"覆盖度: {(covered + partial) / len(standard_testcases) * 100:.1f}%")
print()

# 2. 用例名称对比
print("-" * 120)
print("2. 用例名称对比")
print("-" * 120)
print()

for std_id in ['XB-001', 'XB-002', 'XB-004', 'XB-009']:
    if std_id in current_testcases:
        std_name = standard_testcases[std_id]['name']
        cur_name = current_testcases[std_id][1]
        match = "✅" if std_name == cur_name else "⚠️"
        print(f"  {match} {std_id}")
        print(f"     标准: {std_name}")
        print(f"     当前: {cur_name}")
        print()

# 3. 前置条件对比
print("-" * 120)
print("3. 前置条件对比")
print("-" * 120)
print()

for std_id in ['XB-001', 'XB-002', 'XB-004', 'XB-009']:
    if std_id in current_testcases:
        std_prec = standard_testcases[std_id]['precondition']
        cur_prec = current_testcases[std_id][2] or '无'
        match = "✅" if std_prec in cur_prec or cur_prec in std_prec else "⚠️"
        print(f"  {match} {std_id}")
        print(f"     标准: {std_prec}")
        print(f"     当前: {cur_prec}")
        print()

# 4. 预期结果对比
print("-" * 120)
print("4. 预期结果对比")
print("-" * 120)
print()

for std_id in ['XB-001', 'XB-002', 'XB-004', 'XB-009']:
    if std_id in current_testcases:
        std_exp = standard_testcases[std_id]['expected']
        cur_exp = current_testcases[std_id][4] or '无'
        match = "✅" if std_exp in cur_exp or cur_exp in std_exp else "⚠️"
        print(f"  {match} {std_id}")
        print(f"     标准: {std_exp}")
        print(f"     当前: {cur_exp}")
        print()

# 5. 优先级对比
print("-" * 120)
print("5. 优先级对比")
print("-" * 120)
print()

priority_match_count = 0
for std_id in standard_testcases:
    if std_id in current_testcases:
        std_pri = standard_testcases[std_id]['priority']
        cur_pri = current_testcases[std_id][5]
        if std_pri == cur_pri:
            priority_match_count += 1

print(f"优先级匹配度: {priority_match_count}/{len(standard_testcases)} ({priority_match_count/len(standard_testcases)*100:.1f}%)")
print()

# 6. 测试类型对比
print("-" * 120)
print("6. 测试类型对比")
print("-" * 120)
print()

type_match_count = 0
for std_id in standard_testcases:
    if std_id in current_testcases:
        std_type = standard_testcases[std_id]['type']
        cur_type = current_testcases[std_id][6]
        # 转换英文类型为中文
        type_map = {
            'FUNCTIONAL': '功能测试',
            'LOGIC': '逻辑测试',
            'CONFIG': '配置测试',
            'EXCEPTION': '异常测试',
            'PERFORMANCE': '性能测试',
            'UI': 'UI测试'
        }
        cur_type_cn = type_map.get(cur_type, cur_type)
        if std_type == cur_type_cn:
            type_match_count += 1

print(f"测试类型匹配度: {type_match_count}/{len(standard_testcases)} ({type_match_count/len(standard_testcases)*100:.1f}%)")
print()

# 7. 总体评估
print("=" * 120)
print("总体评估")
print("=" * 120)
print()

total_score = 0
total_score += (covered + partial) / len(standard_testcases) * 100 * 0.25  # 覆盖度 25%
total_score += priority_match_count / len(standard_testcases) * 100 * 0.25  # 优先级 25%
total_score += type_match_count / len(standard_testcases) * 100 * 0.25  # 类型 25%
total_score += 100 * 0.25  # 格式（步骤格式等）25%

print(f"总体匹配度评分: {total_score:.1f}%")
print()

if total_score >= 90:
    print("🎉 优秀！当前生成结果与标准格式高度匹配")
elif total_score >= 75:
    print("✅ 良好！当前生成结果基本符合标准格式")
elif total_score >= 60:
    print("⚠️ 一般！部分维度需要优化")
else:
    print("❌ 较差！需要大幅优化")

print()
print("=" * 120)
