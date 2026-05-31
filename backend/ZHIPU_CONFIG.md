# 智谱AI配置指南

## 一、已完成配置

系统已默认配置为使用**智谱AI GLM模型**,替代了原来的OpenAI。

---

## 二、配置说明

### 1. 环境变量配置 (.env)

```env
# LLM Configuration (智谱AI - 默认)
LLM_MODEL_ID=GLM-4.5-Air
LLM_API_KEY=your_zhipu_api_key_here
LLM_BASE_URL=https://open.bigmodel.cn/api/paas/v4/
```

### 2. 可用的智谱模型

| 模型ID | 说明 | 适用场景 |
|--------|------|---------|
| **GLM-4.5-Air** | 轻量级模型,速度快 | 日常使用,快速生成 ✅ |
| **GLM-4** | 标准模型,平衡性能 | 高质量生成 |
| **GLM-4-Plus** | 增强版,更智能 | 复杂分析任务 |
| **GLM-4-Flash** | 超快速模型 | 大批量处理 |

### 3. 获取智谱API Key

1. 访问智谱AI开放平台: https://open.bigmodel.cn/
2. 注册/登录账号
3. 进入控制台
4. 创建API Key
5. 复制Key到.env文件

---

## 三、启动使用

### 1. 配置API Key

编辑 `.env` 文件:

```bash
cd d:\yanqu\backend
notepad .env
```

修改这一行:
```env
LLM_API_KEY=你的智谱API_Key
```

### 2. 启动服务

```bash
cd d:\yanqu\backend
start_server.bat
```

### 3. 验证配置

访问: http://localhost:8000/docs

查看启动日志,应该显示:
```
INFO: LLM模型: GLM-4.5-Air
INFO: LLM_BASE_URL: https://open.bigmodel.cn/api/paas/v4/
```

---

## 四、切换到其他模型

### 切换到GLM-4标准版

```env
LLM_MODEL_ID=GLM-4
```

### 切换到GLM-4-Plus

```env
LLM_MODEL_ID=GLM-4-Plus
```

### 切换回OpenAI (备用)

```env
# 注释掉智谱配置
# LLM_MODEL_ID=GLM-4.5-Air
# LLM_API_KEY=xxx
# LLM_BASE_URL=https://open.bigmodel.cn/api/paas/v4/

# 启用OpenAI
OPENAI_API_KEY=sk-your-key
OPENAI_MODEL=gpt-4
OPENAI_API_BASE=https://api.openai.com/v1
```

然后修改代码 `app/services/llm_analyzer.py`:

```python
def __init__(self):
    self.settings = get_settings()
    # 使用OpenAI
    self.client = OpenAI(
        api_key=self.settings.OPENAI_API_KEY,
        base_url=self.settings.OPENAI_API_BASE
    )
    self.model = self.settings.OPENAI_MODEL
```

---

## 五、智谱AI vs OpenAI对比

| 特性 | 智谱AI GLM-4.5-Air | OpenAI GPT-4 |
|------|-------------------|--------------|
| **中文理解** | ✅ 优秀 | ✅ 优秀 |
| **API兼容性** | ✅ 兼容OpenAI SDK | ✅ 原生 |
| **价格** | 💰 更便宜 | 💰💰 较贵 |
| **速度** | ⚡ 更快 | ⚡ 正常 |
| **国内访问** | ✅ 稳定 | ⚠️ 需要代理 |
| **JSON输出** | ✅ 支持 | ✅ 支持 |

**推荐**: 国内使用智谱AI,访问更稳定,价格更优惠!

---

## 六、常见问题

### Q1: 调用失败,提示API错误

**检查项**:
1. API Key是否正确
2. 网络能否访问 `open.bigmodel.cn`
3. 账户是否有余额/额度

**测试API**:
```bash
curl https://open.bigmodel.cn/api/paas/v4/models \
  -H "Authorization: Bearer your_api_key"
```

### Q2: 生成的测试用例格式不对

智谱AI完全支持JSON格式输出,如果格式有问题:
1. 检查Prompt中的JSON格式要求
2. 查看日志是否有警告信息
3. 尝试使用GLM-4或GLM-4-Plus模型

### Q3: 响应速度慢

- GLM-4.5-Air: 通常1-3秒
- GLM-4: 通常3-5秒
- GLM-4-Plus: 通常5-8秒

如果很慢,检查网络或切换模型。

---

## 七、性能优化建议

### 1. 选择合适的模型

```
日常使用: GLM-4.5-Air (快速,便宜)
复杂分析: GLM-4-Plus (更智能)
大批量: GLM-4-Flash (最快)
```

### 2. 调整Prompt长度

文档内容过长会被截断至50000字符,可以在配置中调整:

```python
# app/services/document_parser.py
if len(text) > 50000:
    text = text[:50000]  # 调整这个值
```

### 3. 使用异步任务

对于大文档,使用Celery异步处理:

```bash
start_celery.bat
```

---

## 八、当前配置状态

✅ **已配置**: 智谱AI GLM-4.5-Air
✅ **API兼容**: OpenAI SDK (无需修改代码)
✅ **功能完整**: 文档分析、测试用例生成、导出

---

## 九、快速开始

```bash
# 1. 配置API Key
cd d:\yanqu\backend
notepad .env
# 修改: LLM_API_KEY=你的Key

# 2. 启动服务
start_server.bat

# 3. 访问API文档
浏览器: http://localhost:8000/docs

# 4. 开始使用
上传文档 → 分析 → 生成测试用例 → 导出
```

---

**现在系统已完全适配智谱AI,可以直接使用!** 🚀
