#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""查询文档分析结果脚本"""

import sys
import json
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app.core.database import SessionLocal
from app.models import Document
from loguru import logger

def view_document(document_id: int):
    """查看文档分析结果"""
    db = SessionLocal()
    
    try:
        # 查询文档
        doc = db.query(Document).filter(Document.id == document_id).first()
        
        if not doc:
            logger.error(f"文档不存在: {document_id}")
            return
        
        print("\n" + "=" * 80)
        print(f"文档ID: {doc.id}")
        print(f"文件名: {doc.filename}")
        print(f"文件类型: {doc.file_type}")
        print(f"文件大小: {doc.file_size} 字节")
        print(f"状态: {doc.status}")
        print(f"创建时间: {doc.created_at}")
        print("=" * 80)
        
        # 查看解析内容
        if doc.parsed_content:
            print("\n📄 【解析后的文档内容】")
            print("-" * 80)
            print(doc.parsed_content[:2000])  # 显示前2000字符
            if len(doc.parsed_content) > 2000:
                print(f"\n... (共{len(doc.parsed_content)}字符，仅显示前2000字符)")
            print("-" * 80)
        else:
            print("\n⚠️ 无解析内容")
        
        # 查看分析结果
        if doc.analysis_result:
            print("\n🤖 【LLM分析结果】")
            print("-" * 80)
            try:
                analysis = json.loads(doc.analysis_result)
                # 格式化显示
                print(json.dumps(analysis, ensure_ascii=False, indent=2))
            except:
                print(doc.analysis_result[:2000])
                if len(doc.analysis_result) > 2000:
                    print(f"\n... (仅显示前2000字符)")
            print("-" * 80)
        else:
            print("\n⚠️ 无分析结果")
        
        # 统计信息
        if doc.analysis_result:
            try:
                analysis = json.loads(doc.analysis_result)
                print("\n📊 【分析统计】")
                print(f"  - 功能点: {len(analysis.get('features', []))} 个")
                print(f"  - 业务规则: {len(analysis.get('business_rules', []))} 个")
                print(f"  - 边界场景: {len(analysis.get('edge_cases', []))} 个")
                print(f"  - 异常场景: {len(analysis.get('exception_scenarios', []))} 个")
                print(f"  - 用户流程: {len(analysis.get('user_flows', []))} 个")
                print(f"  - 数据要求: {len(analysis.get('data_requirements', []))} 个")
                print(f"  - 集成点: {len(analysis.get('integration_points', []))} 个")
            except:
                pass
        
        # 文件路径
        print(f"\n📁 原始文件路径: {doc.file_path}")
        if os.path.exists(doc.file_path):
            print(f"   文件存在: ✅")
        else:
            print(f"   文件存在: ❌")
        
        print("=" * 80 + "\n")
        
    finally:
        db.close()


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="查看文档分析结果")
    parser.add_argument("document_id", type=int, help="文档ID")
    args = parser.parse_args()
    
    view_document(args.document_id)
