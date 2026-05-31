# 系统架构说明

## 架构图

```
┌─────────────────────────────────────────────────────────┐
│                      客户端 (Client)                      │
│              浏览器/cURL/Postman/自定义脚本                │
└────────────────────┬────────────────────────────────────┘
                     │ HTTP/REST API
                     ▼
┌─────────────────────────────────────────────────────────┐
│                  FastAPI Web服务器                       │
│  ┌──────────────────────────────────────────────────┐  │
│  │              API路由层 (Routes)                    │  │
│  │  ┌──────────┬──────────┬───────────┬──────────┐  │  │
│  │  │ Projects │Documents │ Testcases │  Export  │  │  │
│  │  └──────────┴──────────┴───────────┴──────────┘  │  │
│  └──────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────┐  │
│  │           业务逻辑层 (Services)                    │  │
│  │  ┌──────────┬──────────┬───────────┬──────────┐  │  │
│  │  │ Document │   LLM    │ Testcase  │  Export  │  │  │
│  │  │  Parser  │ Analyzer │ Generator │ Service  │  │  │
│  │  └──────────┴──────────┴───────────┴──────────┘  │  │
│  └──────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────┐  │
│  │           数据访问层 (Models/Schemas)              │  │
│  │  ┌──────────┬──────────┬──────────┐              │  │
│  │  │ Project  │ Document │ TestCase  │              │  │
│  │  └──────────┴──────────┴──────────┘              │  │
│  └──────────────────────────────────────────────────┘  │
└────────────────────┬────────────────────────────────────┘
                     │
        ┌────────────┴────────────┐
        ▼                         ▼
┌──────────────┐         ┌──────────────┐
│   SQLite/    │         │    Redis     │
│ PostgreSQL   │         │  (Celery)    │
└──────────────┘         └──────┬───────┘
                                │
                                ▼
                       ┌──────────────┐
                       │   Celery     │
                       │   Worker     │
                       └──────────────┘
                                │
                                ▼
                       ┌──────────────┐
                       │   OpenAI     │
                       │   GPT-4/3.5  │
                       └──────────────┘
```

## 分层架构

### 1. API路由层 (app/api/)

**职责**: 处理HTTP请求,参数验证,响应格式化

**模块**:
- `projects.py`: 项目管理API
- `documents.py`: 文档管理API
- `testcases.py`: 测试用例管理API
- `export.py`: 导出服务API

**特点**:
- RESTful设计
- 统一错误处理
- 请求/响应模型使用Pydantic

### 2. 业务逻辑层 (app/services/)

**职责**: 核心业务逻辑实现

**模块**:

#### document_parser.py - 文档解析
```
输入: 文件路径 + 文件类型
输出: 解析后的文本内容

流程:
1. 根据文件类型选择解析器
2. 提取文本内容
3. 清洗和结构化
4. 返回处理后的内容
```

#### llm_analyzer.py - LLM分析
```
输入: 文档文本内容
输出: 结构化分析结果 (JSON)

流程:
1. 构建Prompt
2. 调用OpenAI API
3. 解析JSON响应
4. 返回分析结果

分析维度:
- 功能点识别
- 业务规则提取
- 边界条件分析
- 异常场景识别
- 用户流程提取
- 数据要求分析
```

#### testcase_generator.py - 测试用例生成
```
输入: LLM分析结果
输出: 测试用例列表

流程:
1. 构建Prompt
2. 调用OpenAI API
3. 解析测试用例
4. 分类和优先级划分
5. 返回测试用例列表

生成类型:
- 功能性测试 (P0/P1)
- 边界条件测试 (P1/P2)
- 异常场景测试 (P1/P2)
- 兼容性测试 (P2/P3)
- 性能测试 (P2/P3)
```

#### export_service.py - 导出服务
```
输入: 测试用例列表
输出: Excel/JSON/HTML文件

支持格式:
- Excel: 按分类分sheet,样式美化
- JSON: 标准JSON格式
- HTML: 可视化报告
```

### 3. 数据访问层 (app/models/)

**职责**: 数据库表结构定义,ORM映射

**实体关系**:
```
Project (1) ──── (N) Document (1) ──── (N) TestCase
  │                                       │
  └─────────────── (N) ───────────────────┘
```

### 4. 数据验证层 (app/schemas/)

**职责**: 请求/响应数据验证

**使用**: Pydantic模型
- 自动类型检查
- 数据格式验证
- API文档生成

## 数据流

### 文档处理流程

```
用户上传文档
    │
    ▼
[API] POST /documents/upload/{project_id}
    │
    ▼
保存文件到 uploads/{project_id}/
    │
    ▼
创建Document记录 (status=pending)
    │
    ▼
[API] POST /documents/{id}/analyze
    │
    ├─→ 解析文档 (DocumentParser)
    │       │
    │       ▼
    │  提取文本内容
    │       │
    │       ▼
    │  更新Document.parsed_content
    │
    ├─→ LLM分析 (LLMAnalyzer)
    │       │
    │       ▼
    │  构建Prompt
    │       │
    │       ▼
    │  调用OpenAI API
    │       │
    │       ▼
    │  解析JSON响应
    │       │
    │       ▼
    │  更新Document.analysis_result
    │
    ▼
更新Document.status = completed
```

### 测试用例生成流程

```
[API] POST /documents/{id}/generate
    │
    ▼
读取Document.analysis_result
    │
    ▼
生成测试用例 (TestCaseGenerator)
    │
    ├─→ 构建Prompt
    │       │
    │       ▼
    │  调用OpenAI API
    │       │
    │       ▼
    │  解析测试用例JSON
    │
    ▼
批量创建TestCase记录
    │
    ▼
返回生成的测试用例数量
```

### 导出流程

```
[API] POST /export/project/{id}/excel
    │
    ▼
查询项目所有TestCase
    │
    ▼
转换为字典格式
    │
    ▼
调用ExportService.export_to_excel()
    │
    ├─→ 创建Workbook
    ├─→ 按分类创建Sheet
    ├─→ 写入数据
    └─→ 设置样式
    │
    ▼
返回Excel文件流
```

## 异步任务架构

### Celery任务流程

```
[API] 触发异步任务
    │
    ▼
发送任务到Redis消息队列
    │
    ▼
Celery Worker从队列获取任务
    │
    ▼
执行任务:
  1. 解析文档
  2. LLM分析
  3. 生成测试用例
  4. 保存到数据库
    │
    ▼
更新任务状态
    │
    ▼
结果存储到Redis
```

### 任务状态

```
PENDING → PROCESSING → COMPLETED
                      ↓
                    FAILED
```

## 配置管理

### 环境变量 (.env)

```
应用配置:
- APP_NAME, APP_VERSION, DEBUG, SECRET_KEY

OpenAI配置:
- OPENAI_API_KEY, OPENAI_MODEL, OPENAI_API_BASE

数据库配置:
- DATABASE_URL

Redis配置:
- REDIS_URL, CELERY_BROKER_URL, CELERY_RESULT_BACKEND

文件配置:
- MAX_FILE_SIZE, UPLOAD_DIR, SUPPORTED_FORMATS
```

### 配置加载

```
config.py (Settings类)
    │
    ├─→ 读取.env文件
    ├─→ 环境变量覆盖
    └─→ 提供配置单例 (lru_cache)
```

## 错误处理

### 层级

```
1. API层: HTTPException
2. 服务层: 自定义Exception
3. 数据库层: 事务回滚
4. LLM调用: 自动重试 (tenacity)
```

### 日志记录

```
使用loguru进行日志记录:
- info: 正常操作
- warning: 警告信息
- error: 错误信息
```

## 扩展点

1. **多LLM支持**: 修改LLMClient,添加适配器模式
2. **用户认证**: 添加JWT中间件
3. **缓存层**: Redis缓存分析结果
4. **消息队列**: RabbitMQ替代Redis
5. **数据库**: 支持更多数据库类型
6. **文件存储**: OSS/S3云存储
7. **前端**: Vue/React SPA
8. **监控**: Prometheus + Grafana

## 性能优化

1. **数据库**: 索引优化,连接池
2. **LLM调用**: 缓存,批量处理
3. **文件处理**: 流式读取,异步IO
4. **API**: 分页,缓存,CDN
5. **Celery**: 并发worker,任务优先级

## 安全考虑

1. **API Key**: 环境变量存储
2. **文件上传**: 类型验证,大小限制
3. **SQL注入**: ORM参数化
4. **CORS**: 配置允许源
5. **Rate Limiting**: 请求频率限制
6. **输入验证**: Pydantic模型
