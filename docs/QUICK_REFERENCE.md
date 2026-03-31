# AI Reiner 快速参考卡

## 常用命令

### 启动服务器
```bash
# Mock 模式（快速测试）
bash scripts/start-server.sh mock

# 本地 LLM 模式
bash scripts/start-server.sh local

# Anthropic Claude
export ANTHROPIC_API_KEY=sk-xxx
bash scripts/start-server.sh anthropic

# OpenAI GPT
export OPENAI_API_KEY=sk-xxx
bash scripts/start-server.sh openai

# DeepSeek
export DEEPSEEK_API_KEY=sk-xxx
bash scripts/start-server.sh deepseek
```

### 运行时切换 LLM 提供商
```bash
# 切换到不同提供商（无需重启）
curl -X POST http://localhost:7654/api/v1/provider/switch \
  -H "Content-Type: application/json" \
  -d '{"provider": "deepseek"}'

# 查看当前提供商信息
curl http://localhost:7654/api/v1/provider
```

### 停止服务器
```bash
# 优雅停止（推荐）
bash scripts/stop-server.sh

# 强制停止
bash scripts/stop-server.sh --force
```

### 重启服务器
```bash
# 重启并指定模式
bash scripts/restart-server.sh mock
bash scripts/restart-server.sh local
```

### CLI 工具
```bash
# 激活环境
conda activate ai-reiner

# 捕获对话
python -m ai_reiner.cli capture chat.txt

# 管道输入
cat chat.txt | python -m ai_reiner.cli capture -

# 查看状态
python -m ai_reiner.cli status

# 配置管理
python -m ai_reiner.cli config list

# 查看历史
python -m ai_reiner.cli history

# 重新归纳
python -m ai_reiner.cli refine <capture-id>
```

### VS Code 插件
```bash
cd packages/vscode-extension
npm install
code .
# 按 F5 启动调试
```

### VS Code 快捷键
```
Ctrl+Alt+R       捕获选中内容
Ctrl+Alt+Shift+R 从剪贴板捕获
Ctrl+Alt+O       捕获（带选项）
```

## 文档类型

| 类型 | 用途 | 关键词 |
|------|------|--------|
| `research` | 研究笔记 | 研究、学习、分析、对比 |
| `design` | 设计文档 | 架构、设计、方案、接口 |
| `issue` | 问题排查 | bug、错误、修复、问题 |

## API 端点

### 核心 API
```bash
# 健康检查
GET /

# 捕获对话
POST /api/v1/capture

# 归纳对话
POST /api/v1/refine

# 列出捕获
GET /api/v1/captures

# 获取单个捕获
GET /api/v1/captures/{id}

# 删除捕获
DELETE /api/v1/captures/{id}
```

### LLM 提供商管理
```bash
# 查看提供商信息
GET /api/v1/provider

# 切换提供商
POST /api/v1/provider/switch
Body: {"provider": "mock|local|anthropic|openai|deepseek"}
```

### 模板管理
```bash
# 列出所有模板
GET /api/v1/templates

# 获取模板内容
GET /api/v1/templates/{name}

# 保存/更新模板
PUT /api/v1/templates/{name}
Body: {"content": "...", "description": "..."}

# 删除自定义模板
DELETE /api/v1/templates/{name}
```

### 去重与关联
```bash
# 查找相似捕获
GET /api/v1/captures/{id}/similar?threshold=0.7&limit=10

# 获取关联捕获
GET /api/v1/captures/{id}/related?max_depth=2

# 创建关联
POST /api/v1/captures/{id}/associate
Body: {"related_id": "xxx", "association_type": "similar"}

# 获取关联列表
GET /api/v1/captures/{id}/associations
```

### WebSocket
```bash
# WebSocket 连接
WS /ws

# 订阅捕获更新
{"action": "subscribe", "capture_id": "xxx"}

# 取消订阅
{"action": "unsubscribe", "capture_id": "xxx"}

# 心跳
{"action": "ping"}
```

## VS Code 命令

### 捕获命令
```
AI Reiner: Capture Selection
AI Reiner: Capture from Clipboard
AI Reiner: Capture with Options...
```

### 模板命令
```
AI Reiner: List Templates
AI Reiner: Edit Template
AI Reiner: New Template
AI Reiner: Delete Template
```

## 目录结构

```
~/.refiner/               # 配置和数据
├── config.yaml          # 配置文件
├── models/              # 本地模型
├── templates/           # 自定义模板
└── logs/               # 日志文件

~/AI_Knowledge/          # 输出目录
```

## 快速故障排查

```bash
# 查看服务器状态
python -m ai_reiner.cli status

# 检查端口占用
lsof -i :7654

# 查看日志
tail -f packages/refiner-server/src/refiner.log

# 重启服务器
bash scripts/restart-server.sh mock
```

## 示例用法

```bash
# 1. 研究笔记
python -m ai_reiner.cli capture notes.txt --type research

# 2. Bug 修复
python -m ai_reiner.cli capture bug.txt --type issue

# 3. 架构设计
python -m ai_reiner.cli capture design.txt --type design

# 4. 从剪贴板
pbpaste | python -m ai_reiner.cli capture -
```

## 获取帮助

```bash
# CLI 帮助
python -m ai_reiner.cli --help

# 命令帮助
python -m ai_reiner.cli capture --help

# 完整文档
cat docs/usage-guide.md
```

## 项目链接

- README: `cat README.md`
- 进度: `cat PROGRESS.md`
- 使用指南: `cat docs/usage-guide.md`
- 故障排查: `cat docs/troubleshooting.md`
