# API使用示例

本文档提供详细的API使用示例,帮助你快速上手。

## 前提条件

1. 服务已启动: `start_server.bat`
2. 已配置OpenAI API Key
3. 准备一个测试文档 (Word/PDF/Markdown/TXT)

## 示例1: 完整流程

### Step 1: 创建项目

```bash
curl -X POST "http://localhost:8000/api/projects/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "RPG游戏测试项目",
    "description": "角色扮演游戏策划案测试用例生成"
  }'
```

**响应:**
```json
{
  "id": 1,
  "name": "RPG游戏测试项目",
  "description": "角色扮演游戏策划案测试用例生成",
  "created_at": "2024-01-15T10:30:00",
  "updated_at": "2024-01-15T10:30:00"
}
```

### Step 2: 上传策划文档

```bash
# 上传Word文档
curl -X POST "http://localhost:8000/api/documents/upload/1" \
  -F "file=@/path/to/game_design.docx"

# 或上传PDF
curl -X POST "http://localhost:8000/api/documents/upload/1" \
  -F "file=@/path/to/game_design.pdf"
```

**响应:**
```json
{
  "id": 1,
  "project_id": 1,
  "filename": "game_design.docx",
  "file_type": "docx",
  "file_size": 2048576,
  "status": "pending",
  "created_at": "2024-01-15T10:31:00"
}
```

### Step 3: 分析文档

```bash
curl -X POST "http://localhost:8000/api/documents/1/analyze"
```

**响应:**
```json
{
  "message": "文档分析完成",
  "document_id": 1,
  "analysis_result": {
    "features": [
      {
        "name": "玩家登录系统",
        "description": "玩家通过账号密码登录游戏",
        "type": "核心功能"
      },
      {
        "name": "角色创建系统",
        "description": "新玩家创建游戏角色,选择职业和外观",
        "type": "核心功能"
      }
    ],
    "business_rules": [...],
    "edge_cases": [...],
    ...
  }
}
```

### Step 4: 生成测试用例

```bash
curl -X POST "http://localhost:8000/api/documents/1/generate"
```

**响应:**
```json
{
  "message": "测试用例生成完成",
  "document_id": 1,
  "testcase_count": 35
}
```

### Step 5: 查看生成的测试用例

```bash
# 获取所有测试用例
curl "http://localhost:8000/api/testcases/project/1"

# 只看P0优先级
curl "http://localhost:8000/api/testcases/project/1?priority=P0"

# 只看功能性测试
curl "http://localhost:8000/api/testcases/project/1?category=functional"
```

**响应:**
```json
{
  "total": 35,
  "testcases": [
    {
      "id": 1,
      "title": "验证玩家使用正确账号密码登录",
      "priority": "P0",
      "category": "functional",
      "precondition": "玩家已注册账号",
      "steps": "[\"打开游戏登录界面\", \"输入正确的用户名和密码\", \"点击登录按钮\"]",
      "expected_result": "成功登录并进入游戏主界面",
      "status": "draft",
      "tags": ["登录", "核心功能"],
      "created_at": "2024-01-15T10:32:00"
    }
  ]
}
```

### Step 6: 导出测试用例

```bash
# 导出Excel
curl -X POST "http://localhost:8000/api/export/project/1/excel" \
  --output testcases.xlsx

# 导出JSON
curl -X POST "http://localhost:8000/api/export/project/1/json" \
  --output testcases.json

# 导出HTML报告
curl "http://localhost:8000/api/export/project/1/html" \
  --output testcases.html
```

## 示例2: Python脚本调用

```python
import requests
import json

BASE_URL = "http://localhost:8000"

# 1. 创建项目
response = requests.post(
    f"{BASE_URL}/api/projects/",
    json={
        "name": "我的游戏项目",
        "description": "测试项目"
    }
)
project = response.json()
project_id = project["id"]
print(f"项目创建成功, ID: {project_id}")

# 2. 上传文档
with open("game_design.docx", "rb") as f:
    response = requests.post(
        f"{BASE_URL}/api/documents/upload/{project_id}",
        files={"file": ("game_design.docx", f)}
    )
    document = response.json()
    document_id = document["id"]
    print(f"文档上传成功, ID: {document_id}")

# 3. 分析文档
response = requests.post(
    f"{BASE_URL}/api/documents/{document_id}/analyze"
)
print(f"文档分析完成")

# 4. 生成测试用例
response = requests.post(
    f"{BASE_URL}/api/documents/{document_id}/generate"
)
result = response.json()
print(f"生成了 {result['testcase_count']} 个测试用例")

# 5. 获取测试用例
response = requests.get(
    f"{BASE_URL}/api/testcases/project/{project_id}"
)
testcases = response.json()
print(f"总共有 {testcases['total']} 个测试用例")

# 6. 导出Excel
response = requests.post(
    f"{BASE_URL}/api/export/project/{project_id}/excel"
)
with open("testcases.xlsx", "wb") as f:
    f.write(response.content)
print("Excel导出成功")
```

## 示例3: 更新测试用例状态

```bash
# 更新单个测试用例
curl -X PUT "http://localhost:8000/api/testcases/1" \
  -H "Content-Type: application/json" \
  -d '{
    "status": "passed",
    "actual_result": "测试通过,登录成功"
  }'

# 批量更新状态
curl -X POST "http://localhost:8000/api/testcases/batch-update-status" \
  -H "Content-Type: application/json" \
  -d '{
    "testcase_ids": [1, 2, 3, 4, 5],
    "status": "ready"
  }'
```

## 示例4: 获取统计信息

```bash
curl "http://localhost:8000/api/testcases/statistics/1"
```

**响应:**
```json
{
  "project_id": 1,
  "total": 35,
  "by_priority": {
    "P0": 5,
    "P1": 12,
    "P2": 10,
    "P3": 8
  },
  "by_category": {
    "functional": 15,
    "compatibility": 5,
    "performance": 8,
    "security": 4,
    "usability": 3
  },
  "by_status": {
    "draft": 35,
    "ready": 0,
    "passed": 0,
    "failed": 0,
    "blocked": 0
  }
}
```

## 示例5: 删除资源

```bash
# 删除测试用例
curl -X DELETE "http://localhost:8000/api/testcases/1"

# 删除文档 (同时删除关联的测试用例)
curl -X DELETE "http://localhost:8000/api/documents/1"

# 删除项目 (同时删除关联的文档和测试用例)
curl -X DELETE "http://localhost:8000/api/projects/1"
```

## 错误处理

### 常见错误码

- **400**: 请求参数错误
- **404**: 资源不存在
- **500**: 服务器内部错误

### 错误响应示例

```json
{
  "detail": "文档不存在"
}
```

```json
{
  "detail": "不支持的文件类型。支持的类型: docx, pdf, md, txt"
}
```

## 使用Swagger UI

最方便的方式是通过Swagger UI测试API:

1. 浏览器访问: http://localhost:8000/docs
2. 选择要测试的API端点
3. 点击 "Try it out"
4. 填写参数
5. 点击 "Execute"
6. 查看响应

Swagger UI提供了完整的API文档和交互式测试界面。

## 提示与技巧

1. **分页查询**: 使用 `skip` 和 `limit` 参数
   ```
   GET /api/testcases/project/1?skip=0&limit=20
   ```

2. **组合筛选**: 可以同时使用多个筛选条件
   ```
   GET /api/testcases/project/1?priority=P0&category=functional
   ```

3. **查看进度**: 文档处理时检查状态
   ```
   GET /api/documents/1/status
   ```

4. **测试特定场景**: 手动创建特定测试用例
   ```
   POST /api/testcases/
   {
     "document_id": 1,
     "project_id": 1,
     "title": "自定义测试",
     "priority": "P1",
     "category": "functional",
     "steps": "[\"步骤1\", \"步骤2\"]",
     "expected_result": "预期结果"
   }
   ```

## 下一步

- 📖 查看完整API文档: http://localhost:8000/docs
- 📝 阅读QUICKSTART.md了解快速开始
- 🔧 查看源码了解实现细节
- 🚀 根据需求定制功能
