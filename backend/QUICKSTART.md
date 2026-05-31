# 快速开始指南

## 5分钟快速上手

### 步骤1: 安装依赖

```bash
cd backend
setup.bat
```

### 步骤2: 配置API Key

1. 复制配置文件:
```bash
copy .env.example .env
```

2. 编辑 `.env` 文件,设置你的OpenAI API Key:
```env
OPENAI_API_KEY=sk-your-api-key-here
```

### 步骤3: 启动服务

```bash
start_server.bat
```

服务启动后,浏览器访问: http://localhost:8000/docs

### 步骤4: 测试API

在Swagger UI中直接测试,或使用提供的测试脚本:

```bash
python test_api.py
```

## 完整使用流程

### 1️⃣ 创建项目

**请求:**
```
POST /api/projects/
Content-Type: application/json

{
  "name": "我的游戏项目",
  "description": "RPG游戏策划案"
}
```

**响应:**
```json
{
  "id": 1,
  "name": "我的游戏项目",
  "description": "RPG游戏策划案",
  "created_at": "2024-01-01T00:00:00",
  "updated_at": "2024-01-01T00:00:00"
}
```

### 2️⃣ 上传策划文档

**请求:**
```
POST /api/documents/upload/1
Content-Type: multipart/form-data

file: your_document.docx
```

支持格式: `.docx`, `.pdf`, `.md`, `.txt`

### 3️⃣ 分析文档 (调用LLM)

**请求:**
```
POST /api/documents/1/analyze
```

**处理流程:**
1. 解析文档内容
2. LLM分析提取:
   - 功能点
   - 业务规则
   - 边界条件
   - 异常场景
   - 用户流程
   - 数据要求

**响应:**
```json
{
  "message": "文档分析完成",
  "document_id": 1,
  "analysis_result": {
    "features": [...],
    "business_rules": [...],
    ...
  }
}
```

### 4️⃣ 生成测试用例

**请求:**
```
POST /api/documents/1/generate
```

**生成内容:**
- ✅ 功能性测试用例 (P0/P1)
- ✅ 边界条件测试 (P1/P2)
- ✅ 异常场景测试 (P1/P2)
- ✅ 兼容性测试 (P2/P3)
- ✅ 性能测试 (P2/P3)

**响应:**
```json
{
  "message": "测试用例生成完成",
  "document_id": 1,
  "testcase_count": 25
}
```

### 5️⃣ 查看测试用例

**请求:**
```
GET /api/testcases/project/1
```

**筛选参数:**
- `?priority=P0` - 按优先级筛选
- `?category=functional` - 按分类筛选
- `?status=ready` - 按状态筛选

### 6️⃣ 导出测试用例

**导出Excel:**
```
POST /api/export/project/1/excel
```

**导出JSON:**
```
POST /api/export/project/1/json
```

**导出HTML:**
```
GET /api/export/project/1/html
```

## 测试用例示例

生成的测试用例格式:

```json
{
  "id": 1,
  "title": "验证玩家登录功能",
  "priority": "P0",
  "category": "functional",
  "precondition": "玩家已注册账号",
  "steps": [
    "打开游戏登录界面",
    "输入正确的用户名和密码",
    "点击登录按钮"
  ],
  "expected_result": "成功登录并进入游戏主界面",
  "status": "draft",
  "tags": ["登录", "核心功能"]
}
```

## 常见问题排查

### 问题1: 服务启动失败

**检查项:**
- Python版本 >= 3.10
- 虚拟环境已激活
- 依赖已安装: `pip install -r requirements.txt`

### 问题2: LLM调用失败

**检查项:**
- OPENAI_API_KEY是否正确
- 网络能否访问 api.openai.com
- API配额是否充足

### 问题3: 文档解析失败

**检查项:**
- 文件格式是否支持
- 文件是否损坏
- 文件大小是否超限(默认10MB)

### 问题4: Celery任务不执行

**检查项:**
- Redis服务是否运行
- Celery Worker是否启动
- 查看Celery日志

## 高级使用

### 使用异步任务

如需后台处理大文档,使用Celery异步任务:

1. 启动Redis
2. 启动Celery Worker: `start_celery.bat`
3. API调用会自动使用异步处理

### 更换LLM模型

编辑 `.env`:
```env
# 使用GPT-3.5 (更快更便宜)
OPENAI_MODEL=gpt-3.5-turbo

# 使用GPT-4 (更智能)
OPENAI_MODEL=gpt-4
```

### 使用PostgreSQL数据库

编辑 `.env`:
```env
DATABASE_URL=postgresql://user:password@localhost/testcase_db
```

## 下一步

- 📖 查看完整API文档: http://localhost:8000/docs
- 🔧 查看源码了解实现细节
- 📝 根据需求定制Prompt模板
- 🚀 部署到生产环境
