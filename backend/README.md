# 游戏策划案测试用例智能生成系统

基于FastAPI和OpenAI LLM的智能测试用例生成系统,能够解析游戏策划文档并自动生成结构化测试用例。

## 功能特性

- ✅ 支持多种文档格式解析 (Word/PDF/Markdown/TXT)
- ✅ 基于GPT-4的智能文档分析
- ✅ 自动识别功能点、业务逻辑、边界条件、异常场景
- ✅ 生成结构化测试用例 (功能性/兼容性/性能/安全性/易用性)
- ✅ 测试用例优先级划分 (P0/P1/P2/P3)
- ✅ 支持导出Excel/JSON/HTML格式
- ✅ RESTful API接口
- ✅ 异步任务处理 (Celery + Redis)
- ✅ 完整的API文档 (Swagger/OpenAPI)

## 技术栈

- **后端框架**: FastAPI
- **LLM服务**: OpenAI GPT-4/GPT-3.5
- **数据库**: SQLite/PostgreSQL + SQLAlchemy
- **任务队列**: Celery + Redis
- **文档解析**: python-docx, PyPDF2, pdfplumber, markdown
- **导出**: openpyxl

## 快速开始

### 1. 环境准备

```bash
# 进入后端目录
cd backend

# 运行安装脚本
setup.bat
```

或手动安装:

```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
venv\Scripts\activate.bat

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
# 复制环境配置文件
copy .env.example .env

# 编辑.env文件,配置OpenAI API Key
```

编辑 `.env` 文件:

```env
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4
DATABASE_URL=sqlite:///./testcase_generator.db
REDIS_URL=redis://localhost:6379/0
```

### 3. 启动服务

```bash
# 启动FastAPI Web服务
start_server.bat
```

服务启动后访问:
- API文档: http://localhost:8000/docs
- 备用文档: http://localhost:8000/redoc

### 4. (可选) 启动Celery Worker

如需使用异步任务处理,需要:

1. 安装并启动Redis服务
2. 运行:

```bash
start_celery.bat
```

## API使用示例

### 1. 创建项目

```bash
curl -X POST "http://localhost:8000/api/projects/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "测试项目",
    "description": "游戏策划案测试用例生成"
  }'
```

### 2. 上传文档

```bash
curl -X POST "http://localhost:8000/api/documents/upload/1" \
  -F "file=@/path/to/your/document.docx"
```

### 3. 分析文档

```bash
curl -X POST "http://localhost:8000/api/documents/1/analyze"
```

### 4. 生成测试用例

```bash
curl -X POST "http://localhost:8000/api/documents/1/generate"
```

### 5. 查看测试用例

```bash
curl "http://localhost:8000/api/testcases/project/1"
```

### 6. 导出测试用例

```bash
# 导出Excel
curl -X POST "http://localhost:8000/api/export/project/1/excel" \
  --output testcases.xlsx

# 导出JSON
curl -X POST "http://localhost:8000/api/export/project/1/json" \
  --output testcases.json

# 导出HTML
curl "http://localhost:8000/api/export/project/1/html" \
  --output testcases.html
```

## 项目结构

```
backend/
├── app/
│   ├── main.py                 # FastAPI应用入口
│   ├── config.py               # 配置管理
│   ├── models/                 # 数据库模型
│   │   ├── project.py          # 项目模型
│   │   ├── document.py         # 文档模型
│   │   └── testcase.py         # 测试用例模型
│   ├── schemas/                # Pydantic数据模型
│   ├── api/                    # API路由
│   │   ├── projects.py         # 项目管理API
│   │   ├── documents.py        # 文档管理API
│   │   ├── testcases.py        # 测试用例API
│   │   └── export.py           # 导出API
│   ├── services/               # 业务逻辑层
│   │   ├── document_parser.py  # 文档解析服务
│   │   ├── llm_analyzer.py     # LLM分析服务
│   │   ├── testcase_generator.py # 测试用例生成
│   │   └── export_service.py   # 导出服务
│   ├── core/                   # 核心组件
│   │   ├── database.py         # 数据库连接
│   │   └── celery_app.py       # Celery配置
│   └── tasks/                  # Celery任务
│       └── document_tasks.py   # 文档处理任务
├── requirements.txt
├── .env.example
└── README.md
```

## 测试用例分类

### 按类别
- **functional**: 功能性测试
- **compatibility**: 兼容性测试
- **performance**: 性能测试
- **security**: 安全性测试
- **usability**: 易用性测试

### 按优先级
- **P0**: 最高优先级 - 阻塞性问题
- **P1**: 高优先级 - 核心功能
- **P2**: 中优先级 - 重要功能
- **P3**: 低优先级 - 次要功能

## 注意事项

1. **OpenAI API Key**: 必须配置有效的OpenAI API Key才能使用LLM功能
2. **文档大小**: 默认限制10MB,可在.env中调整
3. **Token限制**: 文档内容过长会被截断至50000字符
4. **Redis**: 使用Celery异步任务需要先启动Redis服务
5. **网络**: 需要能够访问OpenAI API

## 常见问题

### Q: LLM调用失败怎么办?
A: 检查OpenAI API Key是否正确,网络是否能访问api.openai.com

### Q: 支持哪些文档格式?
A: 支持.docx, .pdf, .md, .txt格式

### Q: 如何更换LLM模型?
A: 在.env文件中修改OPENAI_MODEL参数,如改为gpt-3.5-turbo

### Q: 能否使用其他LLM服务?
A: 可以,修改llm_analyzer.py中的LLMClient类,替换为其他API

## 许可证

MIT License

## 联系方式

如有问题或建议,请提交Issue或Pull Request。
