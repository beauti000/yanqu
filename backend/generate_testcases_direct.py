#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""直接生成测试用例（绕过API）"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import sqlite3
import json
from app.services.testcase_generator import TestCaseGenerator
from app.core.database import SessionLocal
from app.models.document import Document

def main():
    print("=" * 80)
    print("直接生成测试用例")
    print("=" * 80)
    print()
    
    # 创建数据库会话
    db = SessionLocal()
    
    try:
        # 获取文档
        document = db.query(Document).filter(Document.id == 1).first()
        
        if not document:
            print("❌ 文档不存在")
            return
        
        if not document.analysis_result:
            print("❌ 文档尚未分析")
            return
        
        print(f"文档: {document.filename}")
        print(f"状态: {document.status}")
        print()
        
        # 解析分析结果
        try:
            if isinstance(document.analysis_result, str):
                analysis_result = json.loads(document.analysis_result)
            else:
                analysis_result = document.analysis_result
        except Exception as e:
            print(f"❌ 解析分析结果失败: {e}")
            return
        
        print("分析结果概览:")
        print(f"  功能点: {len(analysis_result.get('features', []))} 个")
        print(f"  业务规则: {len(analysis_result.get('business_rules', []))} 个")
        print(f"  边界场景: {len(analysis_result.get('edge_cases', []))} 个")
        print(f"  异常场景: {len(analysis_result.get('exception_scenarios', []))} 个")
        print()
        
        # 生成测试用例
        print("正在生成测试用例...")
        generator = TestCaseGenerator()
        testcases = generator.generate_testcases(analysis_result)
        
        print(f"✅ 成功生成 {len(testcases)} 个测试用例")
        print()
        
        # 显示前5个测试用例
        print("前5个测试用例预览:")
        for i, tc in enumerate(testcases[:5], 1):
            print(f"\n  [{i}] {tc.get('id', 'N/A')}: {tc.get('name', 'N/A')}")
            print(f"      优先级: {tc.get('priority', 'N/A')}")
            print(f"      类型: {tc.get('type', 'N/A')}")
        
        print()
        print("=" * 80)
        
    except Exception as e:
        print(f"❌ 错误: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    main()
