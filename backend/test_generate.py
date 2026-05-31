import requests
import json

try:
    print("开始调用生成测试用例API...")
    r = requests.post('http://localhost:8000/api/documents/1/generate', timeout=120)
    print(f"状态码: {r.status_code}")
    print(f"响应: {r.text}")
except Exception as e:
    print(f"错误: {e}")
