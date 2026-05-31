#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""测试格式化方法"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.testcase_generator import TestCaseGenerator

gen = TestCaseGenerator()

# 测试文本
text = '玩家拥有"优秀寻宝图"'
result = gen._normalize_text_format(text)

print('输入:', repr(text))
print('输出:', repr(result))
print('是否包含英文双引号 (chr 34):', chr(34) in result)
print('是否包含中文双引号 (chr 8220):', chr(8220) in result)
