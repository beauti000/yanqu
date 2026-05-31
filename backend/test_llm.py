#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""测试LLM连接"""

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app.services.llm_analyzer import LLMClient

print("测试LLM连接...")
print()

try:
    client = LLMClient()
    print(f"模型: {client.model}")
    print(f"Base URL: {client.client.base_url}")
    print()
    
    print("发送测试请求...")
    response = client.chat_completion(
        messages=[{"role": "user", "content": "你好，请回复'测试成功'"}],
        temperature=0.5,
        max_tokens=50
    )
    
    print(f"✅ LLM响应: {response}")
    
except Exception as e:
    print(f"❌ LLM调用失败: {e}")
    import traceback
    traceback.print_exc()
