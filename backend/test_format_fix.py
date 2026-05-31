#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""测试引号格式化修复效果"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.testcase_generator import TestCaseGenerator

def test_normalize_text_format():
    """测试文本格式化方法"""
    generator = TestCaseGenerator()
    
    test_cases = [
        # (输入, 期望输出)
        ('玩家拥有"优秀寻宝图"', '玩家拥有"优秀寻宝图"'),
        ("玩家拥有'优秀寻宝图'", '玩家拥有"优秀寻宝图"'),
        ('系统提示"已达最大并发数量"', '系统提示"已达最大并发数量"'),
        ('使用[天机卜算]功能', '使用【天机卜算】功能'),
        ('点击(确定)按钮', '点击（确定）按钮'),
        ('混合测试"引号\'和[括号]', '混合测试"引号"和【括号】'),
    ]
    
    print("=" * 80)
    print("引号格式化修复测试")
    print("=" * 80)
    print()
    
    all_passed = True
    for i, (input_text, expected) in enumerate(test_cases, 1):
        result = generator._normalize_text_format(input_text)
        passed = result == expected
        status = "✅ 通过" if passed else "❌ 失败"
        
        print(f"测试 {i}: {status}")
        print(f"  输入:    {repr(input_text)}")
        print(f"  期望:    {repr(expected)}")
        print(f"  实际:    {repr(result)}")
        print()
        
        if not passed:
            all_passed = False
    
    print("=" * 80)
    if all_passed:
        print("✅ 所有测试通过！")
    else:
        print("❌ 部分测试失败，需要进一步修复")
    print("=" * 80)
    
    return all_passed

if __name__ == "__main__":
    test_normalize_text_format()
