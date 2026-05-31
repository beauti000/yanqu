#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""分析当前生成的测试用例结果"""

import sys
import os
import json

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app.core.database import SessionLocal
from app.models import TestCase, Document

db = SessionLocal()

try:
    # 获取文档1的最新测试用例
    testcases = db.query(TestCase).filter(
        TestCase.document_id == 1
    ).order_by(TestCase.tc_id).all()
    
    print("=" * 100)
    print("当前生成的测试用例分析报告")
    print("=" * 100)
    print(f"\n文档ID: 1")
    print(f"测试用例总数: {len(testcases)}")
    print()
    
    if not testcases:
        print("❌ 暂无测试用例，请先生成测试用例")
        sys.exit(0)
    
    # 统计分析
    print("-" * 100)
    print("📊 统计分析")
    print("-" * 100)
    
    # 按优先级统计
    priority_count = {}
    for tc in testcases:
        p = tc.priority.value if hasattr(tc.priority, 'value') else tc.priority
        priority_count[p] = priority_count.get(p, 0) + 1
    print(f"\n优先级分布:")
    for p in ['P0', 'P1', 'P2', 'P3']:
        if priority_count.get(p, 0) > 0:
            print(f"  {p}: {priority_count[p]} 个")
    
    # 按类型统计
    type_count = {}
    for tc in testcases:
        t = tc.test_type.value if hasattr(tc.test_type, 'value') else tc.test_type
        type_count[t] = type_count.get(t, 0) + 1
    print(f"\n测试类型分布:")
    for t, count in sorted(type_count.items()):
        print(f"  {t}: {count} 个")
    
    # 用例编号前缀分析
    prefix_count = {}
    for tc in testcases:
        if tc.tc_id and '-' in tc.tc_id:
            prefix = tc.tc_id.split('-')[0]
            prefix_count[prefix] = prefix_count.get(prefix, 0) + 1
    print(f"\n用例编号前缀分布:")
    for prefix, count in sorted(prefix_count.items()):
        print(f"  {prefix}: {count} 个")
    
    # 详细列表
    print("\n" + "-" * 100)
    print("📝 测试用例详细列表")
    print("-" * 100)
    
    for idx, tc in enumerate(testcases, 1):
        priority = tc.priority.value if hasattr(tc.priority, 'value') else tc.priority
        test_type = tc.test_type.value if hasattr(tc.test_type, 'value') else tc.test_type
        
        print(f"\n【用例 {idx}】")
        print(f"  编号: {tc.tc_id}")
        print(f"  名称: {tc.name}")
        print(f"  优先级: {priority}")
        print(f"  类型: {test_type}")
        print(f"  前置条件: {tc.precondition[:80]}..." if tc.precondition and len(tc.precondition) > 80 else f"  前置条件: {tc.precondition or '无'}")
        
        # 检查步骤格式
        if tc.steps:
            steps_lines = tc.steps.split('\n')
            print(f"  步骤数: {len(steps_lines)}")
            # 检查是否符合 "1. xxx" 格式
            format_ok = all(line.strip().startswith(f"{i+1}.") or not line.strip() for i, line in enumerate(steps_lines) if line.strip())
            print(f"  步骤格式: {'✅ 符合标准' if format_ok else '❌ 不符合标准'}")
        else:
            print(f"  步骤: 无")
        
        print(f"  预期结果: {tc.expected_result[:80]}..." if tc.expected_result and len(tc.expected_result) > 80 else f"  预期结果: {tc.expected_result or '无'}")
    
    # 格式合规性检查
    print("\n" + "=" * 100)
    print("🔍 格式合规性检查")
    print("=" * 100)
    
    issues = []
    
    for tc in testcases:
        tc_id = tc.tc_id or ''
        
        # 检查1: 编号格式
        if not tc_id or not '-' in tc_id:
            issues.append(f"❌ {tc_id}: 编号格式错误，缺少'-'")
        elif tc_id.startswith('TS-'):
            issues.append(f"❌ {tc_id}: 仍使用旧格式TS-前缀")
        
        # 检查2: 名称长度
        if tc.name and len(tc.name) > 30:
            issues.append(f"⚠️ {tc_id}: 名称过长({len(tc.name)}字符)，建议控制在30字以内")
        
        # 检查3: 步骤格式
        if tc.steps:
            steps_lines = tc.steps.split('\n')
            for i, line in enumerate(steps_lines):
                if line.strip() and not line.strip().startswith(f"{i+1}."):
                    issues.append(f"⚠️ {tc_id}: 步骤{i+1}格式不规范")
                    break
        
        # 检查4: 预期结果具体性
        if tc.expected_result:
            # 检查是否包含具体数值或状态
            has_specific = any(char.isdigit() for char in tc.expected_result) or \
                          any(keyword in tc.expected_result for keyword in ['显示', '提示', '成功', '失败', '获得', '扣除'])
            if not has_specific:
                issues.append(f"⚠️ {tc_id}: 预期结果可能不够具体")
    
    if issues:
        print(f"\n发现 {len(issues)} 个问题:")
        for issue in issues[:20]:  # 只显示前20个
            print(f"  {issue}")
        if len(issues) > 20:
            print(f"  ... 还有 {len(issues) - 20} 个问题")
    else:
        print("\n✅ 所有测试用例格式合规！")
    
    # 与标准格式对比
    print("\n" + "=" * 100)
    print("📋 与标准格式对比")
    print("=" * 100)
    
    print("\n标准格式要求 vs 当前生成结果:")
    print("  用例编号格式 (XB-001):     ", "✅ 符合" if any('-' in (tc.tc_id or '') and not (tc.tc_id or '').startswith('TS-') for tc in testcases) else "❌ 不符合")
    print("  用例名称简洁性:            ", "✅ 符合" if testcases and len(testcases[0].name) < 30 else "⚠️ 需优化")
    print("  前置条件具体性:            ", "✅ 符合" if testcases and testcases[0].precondition else "❌ 不符合")
    print("  测试步骤标准化:            ", "✅ 符合" if testcases and testcases[0].steps and '\n' in testcases[0].steps else "❌ 不符合")
    print("  预期结果具体化:            ", "✅ 符合" if testcases and len(testcases[0].expected_result) > 10 else "❌ 不符合")
    print("  优先级合理性:              ", "✅ 符合" if priority_count.get('P0', 0) > 0 else "⚠️ 需优化")
    print("  测试类型准确性:            ", "✅ 符合" if any(t in type_count for t in ['功能测试', '逻辑测试', '配置测试']) else "⚠️ 需优化")
    
finally:
    db.close()
