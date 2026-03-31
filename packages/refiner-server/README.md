# AI Reiner Server

本地服务，负责将 AI 对话归纳为结构化的 Markdown 文档。

## 功能特性

### 核心 API (v1.0)
- ✅ **对话捕获**: 保存原始对话内容
- ✅ **智能归纳**: LLM 驱动的文档生成
- ✅ **三种文档模板**: Research（调研）、Design（设计）、Issue（问题）
- ✅ **Markdown 输出**: 纯文本格式，兼容 Git 和笔记软件

### v1.5 新增功能
- ✅ **多 LLM 支持**: Anthropic Claude、OpenAI GPT、DeepSeek、本地模型
- ✅ **运行时切换**: 无需重启即可切换 LLM 提供商
- ✅ **模板管理**: 创建、编辑、删除自定义模板
- ✅ **去重关联**: 相似文档检测和关联管理
- ✅ **实时进度**: WebSocket 实时进度更新
- ✅ **SQLite 存储**: 持久化存储捕获数据

## 快速开始

### 1. 激活 Conda 环境

```bash
conda activate ai-reiner
```

### 2. 配置 API 密钥

```bash
# 在项目根目录
cp .env.example .env
nano .env  # 填写 ANTHROPIC_API_KEY
```

### 3. 安装依赖

```bash
cd packages/refiner-server
pip install -r requirements.txt
```

### 4. 启动服务

```bash
# 方式 1: 使用启动脚本
./run.sh

# 方式 2: 直接运行
cd src && python main.py

# 方式 3: 使用 uvicorn
uvicorn src.main:app --reload --port 7654
```

服务将在 `http://localhost:7654` 启动。

### 5. 测试 API

```bash
# 在新终端运行测试脚本
./test_api.sh
```

或访问 API 文档：`http://localhost:7654/docs`

## API 使用示例

### 核心 API

#### 捕获对话

```bash
curl -X POST "http://localhost:7654/api/v1/capture" \
  -H "Content-Type: application/json" \
  -d '{
    "source": "vscode",
    "messages": [
      {"role": "user", "content": "如何优化 Python 列表查找？"},
      {"role": "assistant", "content": "可以使用字典或集合来优化..."}
    ],
    "context": {
      "workspace": "my-project",
      "active_file": "main.py",
      "git_branch": "feature/optimize"
    },
    "type": "issue",
    "topic": "Python 性能优化"
  }'
```

### 归纳文档

```bash
curl -X POST "http://localhost:7654/api/v1/refine" \
  -H "Content-Type: application/json" \
  -d '{
    "capture_id": "abc-123-def"
  }'
```

### v1.5 API

#### LLM 提供商管理

```bash
# 查看当前提供商
curl http://localhost:7654/api/v1/provider

# 切换提供商
curl -X POST "http://localhost:7654/api/v1/provider/switch" \
  -H "Content-Type: application/json" \
  -d '{"provider": "deepseek"}'
```

#### 模板管理

```bash
# 列出所有模板
curl http://localhost:7654/api/v1/templates

# 获取模板内容
curl http://localhost:7654/api/v1/templates/research

# 保存自定义模板
curl -X PUT "http://localhost:7654/api/v1/templates/my-template" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "...",
    "description": "My custom template"
  }'

# 删除模板
curl -X DELETE "http://localhost:7654/api/v1/templates/my-template"
```

#### 去重与关联

```bash
# 查找相似文档
curl "http://localhost:7654/api/v1/captures/{id}/similar?threshold=0.7&limit=10"

# 获取关联文档
curl "http://localhost:7654/api/v1/captures/{id}/related?max_depth=2"

# 创建关联
curl -X POST "http://localhost:7654/api/v1/captures/{id}/associate" \
  -H "Content-Type: application/json" \
  -d '{
    "related_id": "other-id",
    "association_type": "similar"
  }'
```

#### WebSocket 实时进度

```javascript
// 连接 WebSocket
const ws = new WebSocket('ws://localhost:7654/ws');

// 订阅捕获更新
ws.send(JSON.stringify({
  action: 'subscribe',
  capture_id: 'abc-123-def'
}));

// 监听进度事件
ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log(`进度: ${data.progress}% - ${data.message}`);
};
```
```

## 目录结构

```
refiner-server/
├── src/
│   ├── main.py              # FastAPI 应用入口
│   ├── config.py            # 配置管理
│   ├── models.py            # 数据模型
│   ├── database.py          # SQLite 数据库
│   ├── api/
│   │   └── routes.py        # API 路由
│   └── services/
│       ├── llm.py           # LLM 调用服务（多提供商）
│       ├── template.py      # 模板渲染服务
│       └── websocket.py     # WebSocket 实时进度
├── templates/               # Jinja2 模板
├── tests/                   # 测试文件
├── run.sh                   # 启动脚本
├── test_api.sh              # API 测试脚本
└── requirements.txt         # Python 依赖
```

## 配置说明

服务通过环境变量和 `.env` 文件配置：

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `REFINER_LLM_PROVIDER` | LLM 提供商 | local |
| `ANTHROPIC_API_KEY` | Anthropic API 密钥 | 可选 |
| `OPENAI_API_KEY` | OpenAI API 密钥 | 可选 |
| `DEEPSEEK_API_KEY` | DeepSeek API 密钥 | 可选 |
| `REFINER_LLM_MODEL` | 使用的模型 | 取决于提供商 |
| `REFINER_PORT` | 服务端口 | 7654 |
| `REFINER_OUTPUT_DIR` | Markdown 输出目录 | ~/AI_Knowledge |
| `REFINER_DATA_DIR` | 数据目录 | ~/.refiner |
| `REFINER_LOG_LEVEL` | 日志级别 | INFO |

### LLM 提供商

| 提供商 | 说明 | 环境变量 |
|--------|------|----------|
| `mock` | 测试模式，返回模拟数据 | 无 |
| `local` | 本地模型 (Qwen2.5-3B) | 无 |
| `anthropic` | Anthropic Claude | `ANTHROPIC_API_KEY` |
| `openai` | OpenAI GPT | `OPENAI_API_KEY` |
| `deepseek` | DeepSeek | `DEEPSEEK_API_KEY` |

## 开发

### 运行测试

```bash
pytest tests/ -v
```

### 代码格式化

```bash
black src/
ruff check src/
```

### 类型检查

```bash
mypy src/
```

## 输出示例

生成的 Markdown 文档示例：

```markdown
---
title: "Python 性能优化 - Issue"
date: "2026-03-22T15:30:00Z"
tags: ["issue", "performance", "python"]
project: "my-project"
type: "Issue"
---

## 1. 核心摘要

讨论了如何优化 Python 列表查找性能，结论是使用字典或集合可以将查找时间从 O(n) 降低到 O(1)。

## 2. 关键要点

- 列表查找的时间复杂度是 O(n)
- 字典和集合的查找时间复杂度是 O(1)
- 对于频繁查找的场景，应该使用字典代替列表
- 使用 `in` 操作符时，集合比列表快得多

## 3. 解决方案

```python
# 优化前（慢）
items = ["apple", "banana", "cherry"]
if "banana" in items:
    pass

# 优化后（快）
items = {"apple", "banana", "cherry"}
if "banana" in items:
    pass
```

## 4. 结论与建议

在需要频繁查找的场景中，优先使用字典或集合。如果需要保持顺序，可以考虑使用 `dict`（Python 3.7+）或 `collections.OrderedDict`。

---

*Generated by AI Reiner at 2026-03-22T15:30:00Z*
```

## 故障排查

### 端口被占用

```bash
# 更换端口
export REFINER_PORT=7655
```

### API 调用失败

- 检查 `.env` 文件中的 API 密钥
- 确认网络连接正常
- 查看日志：`~/.refiner/logs/refiner.log`

### 依赖安装问题

```bash
# 重新安装依赖
pip install --upgrade -r requirements.txt
```

## 相关文档

- [设计文档](../../design/v1.0.0.md)
- [实施计划](../../design/implementation-plan.md)
- [项目 README](../../README.md)
- [使用指南](../../docs/usage-guide.md)
- [快速参考](../../docs/QUICK_REFERENCE.md)

---

**版本**: v1.5 | **最后更新**: 2026-03-31
