"""
API测试脚本
用于测试游戏策划案测试用例生成系统的各项功能
"""
import requests
import json
import time

BASE_URL = "http://localhost:8000"


def test_create_project():
    """测试创建项目"""
    print("\n=== 测试创建项目 ===")
    
    response = requests.post(
        f"{BASE_URL}/api/projects/",
        json={
            "name": "测试游戏项目",
            "description": "这是一个测试用的游戏策划案项目"
        }
    )
    
    print(f"状态码: {response.status_code}")
    print(f"响应: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    
    if response.status_code == 200:
        return response.json()["id"]
    return None


def test_list_projects():
    """测试获取项目列表"""
    print("\n=== 测试获取项目列表 ===")
    
    response = requests.get(f"{BASE_URL}/api/projects/")
    
    print(f"状态码: {response.status_code}")
    print(f"项目数量: {len(response.json())}")
    
    return response.json()


def test_upload_document(project_id):
    """测试上传文档 (需要准备一个测试文档)"""
    print("\n=== 测试上传文档 ===")
    print("提示: 请准备一个测试文档放在当前目录")
    
    # 这里需要实际的文档文件
    # 示例:
    # with open("test_document.docx", "rb") as f:
    #     response = requests.post(
    #         f"{BASE_URL}/api/documents/upload/{project_id}",
    #         files={"file": ("test.docx", f, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")}
    #     )
    
    print("跳过: 需要准备测试文档文件")
    return None


def test_analyze_document(document_id):
    """测试文档分析"""
    print("\n=== 测试文档分析 ===")
    print(f"文档ID: {document_id}")
    
    response = requests.post(
        f"{BASE_URL}/api/documents/{document_id}/analyze"
    )
    
    print(f"状态码: {response.status_code}")
    print(f"响应: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    
    return response.status_code == 200


def test_generate_testcases(document_id):
    """测试生成测试用例"""
    print("\n=== 测试生成测试用例 ===")
    print(f"文档ID: {document_id}")
    
    response = requests.post(
        f"{BASE_URL}/api/documents/{document_id}/generate"
    )
    
    print(f"状态码: {response.status_code}")
    print(f"响应: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    
    return response.status_code == 200


def test_get_testcases(project_id):
    """测试获取测试用例列表"""
    print("\n=== 测试获取测试用例列表 ===")
    
    response = requests.get(
        f"{BASE_URL}/api/testcases/project/{project_id}"
    )
    
    print(f"状态码: {response.status_code}")
    data = response.json()
    print(f"测试用例总数: {data.get('total', 0)}")
    print(f"返回数量: {len(data.get('testcases', []))}")
    
    if data.get('testcases'):
        print("\n第一个测试用例:")
        print(json.dumps(data['testcases'][0], indent=2, ensure_ascii=False))
    
    return data.get('testcases', [])


def test_export_excel(project_id):
    """测试导出Excel"""
    print("\n=== 测试导出Excel ===")
    
    response = requests.post(
        f"{BASE_URL}/api/export/project/{project_id}/excel"
    )
    
    print(f"状态码: {response.status_code}")
    
    if response.status_code == 200:
        with open("testcases_export.xlsx", "wb") as f:
            f.write(response.content)
        print("Excel文件已保存: testcases_export.xlsx")
        return True
    
    return False


def test_export_json(project_id):
    """测试导出JSON"""
    print("\n=== 测试导出JSON ===")
    
    response = requests.post(
        f"{BASE_URL}/api/export/project/{project_id}/json"
    )
    
    print(f"状态码: {response.status_code}")
    
    if response.status_code == 200:
        with open("testcases_export.json", "wb") as f:
            f.write(response.content)
        print("JSON文件已保存: testcases_export.json")
        return True
    
    return False


def test_get_statistics(project_id):
    """测试获取统计信息"""
    print("\n=== 测试获取统计信息 ===")
    
    response = requests.get(
        f"{BASE_URL}/api/testcases/statistics/{project_id}"
    )
    
    print(f"状态码: {response.status_code}")
    if response.status_code == 200:
        print(json.dumps(response.json(), indent=2, ensure_ascii=False))


def main():
    """主测试流程"""
    print("=" * 60)
    print("游戏策划案测试用例生成系统 - API测试")
    print("=" * 60)
    
    # 1. 创建项目
    project_id = test_create_project()
    if not project_id:
        print("❌ 创建项目失败,终止测试")
        return
    
    # 2. 获取项目列表
    test_list_projects()
    
    # 3. 上传文档 (需要手动准备测试文档)
    document_id = test_upload_document(project_id)
    
    if document_id:
        # 4. 分析文档
        if test_analyze_document(document_id):
            # 5. 生成测试用例
            test_generate_testcases(document_id)
    
    # 6. 获取测试用例列表
    testcases = test_get_testcases(project_id)
    
    if testcases:
        # 7. 导出测试
        test_export_excel(project_id)
        test_export_json(project_id)
        
        # 8. 获取统计信息
        test_get_statistics(project_id)
    
    print("\n" + "=" * 60)
    print("✅ 测试完成!")
    print("=" * 60)


if __name__ == "__main__":
    try:
        main()
    except requests.exceptions.ConnectionError:
        print("\n❌ 错误: 无法连接到服务器")
        print("请确保FastAPI服务正在运行: python -m uvicorn app.main:app --reload")
    except Exception as e:
        print(f"\n❌ 测试过程中出现错误: {e}")
        import traceback
        traceback.print_exc()
