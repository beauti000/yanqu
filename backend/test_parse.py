#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""测试分析结果解析"""

import sys
import os
import json
import ast

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app.core.database import SessionLocal
from app.models import Document

db = SessionLocal()

try:
    doc = db.query(Document).filter(Document.id == 1).first()
    
    if not doc:
        print("文档不存在")
        sys.exit(1)
    
    print(f"文档: {doc.filename}")
    print(f"状态: {doc.status}")
    print(f"analysis_result 长度: {len(doc.analysis_result) if doc.analysis_result else 0}")
    print()
    
    if not doc.analysis_result:
        print("❌ 没有分析结果")
        sys.exit(1)
    
    # 尝试解析
    print("尝试解析 analysis_result...")
    
    try:
        # 方法1: 标准JSON
        result = json.loads(doc.analysis_result)
        print("✅ 标准JSON解析成功")
        print(f"包含的键: {list(result.keys())}")
    except json.JSONDecodeError as e1:
        print(f"❌ 标准JSON解析失败: {e1}")
        
        try:
            # 方法2: Python ast
            result = ast.literal_eval(doc.analysis_result)
            print("✅ Python字典格式解析成功")
            print(f"包含的键: {list(result.keys())}")
            
            # 转换为JSON并保存
            json_str = json.dumps(result, ensure_ascii=False)
            doc.analysis_result = json_str
            db.commit()
            print("✅ 已重新保存为标准JSON格式")
            
        except Exception as e2:
            print(f"❌ Python字典格式解析也失败: {e2}")
            print("前200字符:", doc.analysis_result[:200])
            sys.exit(1)
    
    print(f"\n功能点数量: {len(result.get('features', []))}")
    print(f"业务规则数量: {len(result.get('business_rules', []))}")
    print(f"边界场景数量: {len(result.get('edge_cases', []))}")
    
finally:
    db.close()
