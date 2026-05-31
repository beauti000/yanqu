#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""测试文档详情API接口"""

import requests
import json
from datetime import datetime

API_URL = "http://localhost:8000/api/documents/1"

print("=" * 80)
print("测试文档详情API接口")
print("=" * 80)
print(f"\n请求URL: {API_URL}")
print(f"请求时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print()

try:
    response = requests.get(API_URL, timeout=10)
    
    print(f"响应状态码: {response.status_code}")
    print()
    
    if response.status_code == 200:
        data = response.json()
        
        print("✅ 接口调用成功")
        print()
        
        # 基本信息
        print("-" * 80)
        print("📄 文档基本信息")
        print("-" * 80)
        print(f"  文档ID: {data.get('id')}")
        print(f"  项目ID: {data.get('project_id')}")
        print(f"  文件名: {data.get('filename')}")
        print(f"  文件类型: {data.get('file_type')}")
        print(f"  文件大小: {data.get('file_size')} 字节")
        print(f"  状态: {data.get('status')}")
        print(f"  创建时间: {data.get('created_at')}")
        print(f"  更新时间: {data.get('updated_at')}")
        print()
        
        # 分析结果检查
        print("-" * 80)
        print("🔍 分析结果字段检查")
        print("-" * 80)
        
        analysis_result = data.get('analysis_result')
        
        if analysis_result:
            # 如果analysis_result是字符串，尝试解析JSON
            if isinstance(analysis_result, str):
                try:
                    analysis = json.loads(analysis_result)
                    print(f"  ✅ analysis_result字段存在 (JSON字符串格式)")
                    print(f"  📊 分析结果长度: {len(analysis_result)} 字符")
                except json.JSONDecodeError:
                    print(f"  ⚠️ analysis_result字段存在但不是有效JSON")
                    analysis = None
            else:
                analysis = analysis_result
                print(f"  ✅ analysis_result字段存在 (已解析为对象)")
            
            if analysis and isinstance(analysis, dict):
                print()
                print("  分析维度检查:")
                
                # 检查各个维度
                dimensions = [
                    ('features', '功能点'),
                    ('business_rules', '业务规则'),
                    ('edge_cases', '边界场景'),
                    ('exception_scenarios', '异常场景'),
                    ('user_flows', '用户流程'),
                    ('data_requirements', '数据要求'),
                    ('integration_points', '集成点')
                ]
                
                for key, name in dimensions:
                    value = analysis.get(key)
                    if value:
                        if isinstance(value, list):
                            print(f"    ✅ {name} ({key}): {len(value)} 个")
                        else:
                            print(f"    ✅ {name} ({key}): 存在")
                    else:
                        print(f"    ❌ {name} ({key}): 缺失")
                
                # 显示功能点示例
                print()
                print("  功能点示例 (前3个):")
                features = analysis.get('features', [])
                for i, feature in enumerate(features[:3], 1):
                    print(f"    {i}. {feature.get('name', 'N/A')} ({feature.get('type', 'N/A')})")
                
                # 显示业务规则示例
                print()
                print("  业务规则示例 (前3个):")
                rules = analysis.get('business_rules', [])
                for i, rule in enumerate(rules[:3], 1):
                    print(f"    {i}. {rule.get('rule', 'N/A')[:50]}...")
                
                # 显示边界场景示例
                print()
                print("  边界场景示例 (前3个):")
                edges = analysis.get('edge_cases', [])
                for i, edge in enumerate(edges[:3], 1):
                    print(f"    {i}. {edge.get('scenario', 'N/A')[:50]}...")
        else:
            print(f"  ❌ analysis_result字段缺失或为空")
        
        # 解析内容检查
        print()
        print("-" * 80)
        print("📝 解析内容检查")
        print("-" * 80)
        parsed_content = data.get('parsed_content')
        if parsed_content:
            print(f"  ✅ parsed_content字段存在")
            print(f"  📊 解析内容长度: {len(parsed_content)} 字符")
            print(f"  📄 内容预览: {parsed_content[:100]}...")
        else:
            print(f"  ❌ parsed_content字段缺失或为空")
        
        # 完整响应数据（可选）
        print()
        print("-" * 80)
        print("📦 完整响应数据 (JSON)")
        print("-" * 80)
        
        # 创建简化版本用于显示
        display_data = {
            "id": data.get('id'),
            "project_id": data.get('project_id'),
            "filename": data.get('filename'),
            "status": data.get('status'),
            "has_analysis_result": bool(data.get('analysis_result')),
            "has_parsed_content": bool(data.get('parsed_content')),
            "created_at": data.get('created_at'),
            "updated_at": data.get('updated_at')
        }
        print(json.dumps(display_data, ensure_ascii=False, indent=2))
        
    else:
        print(f"❌ 接口调用失败")
        print(f"响应内容: {response.text}")
        
except requests.exceptions.ConnectionError:
    print(f"❌ 连接失败: 无法连接到 {API_URL}")
    print(f"请确保后端服务已启动")
except requests.exceptions.Timeout:
    print(f"❌ 请求超时")
except Exception as e:
    print(f"❌ 错误: {e}")
    import traceback
    traceback.print_exc()

print()
print("=" * 80)
print("测试完成")
print("=" * 80)
