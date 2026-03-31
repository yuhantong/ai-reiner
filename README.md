# AI Reiner

> 智能对话归纳工具 - 将 AI 对话转化为结构化 Markdown 文档

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.9+-blue.svg)](https://www.typescriptlang.org/)
[![License](https://img.shields.io/badge/License-ISC-green.svg)](LICENSE)

---

## ✨ 特性

- 🤖 **多 LLM 支持**：本地模型（Qwen2.5-3B）、Anthropic Claude、OpenAI GPT
- 🎯 **三种文档类型**：研究笔记、设计文档、问题排查
- 💻 **多种入口**：CLI 命令行工具、VS Code 插件、HTTP API
- 🔒 **隐私优先**：本地 LLM 可完全离线使用
- ⚡ **自动识别**：智能检测文档类型和主题
- 📝 **结构化输出**：标准化的 Markdown 格式

---

## 🚀 快速开始

### 一键安装

```bash
bash scripts/install.sh
```

### 启动服务器

```bash
# 使用本地 LLM（推荐）
bash scripts/start-server.sh local

# 或使用 Mock 模式（快速测试）
bash scripts/start-server.sh mock
```

### 捕获对话

```bash
# 从文件捕获
conda activate ai-reiner
python -m ai_reiner.cli capture conversation.txt

# 从管道捕获
cat chat.txt | python -m ai_reiner.cli capture -

# 查看状态
python -m ai_reiner.cli status
```

---

## 📖 使用文档

### 核心功能

- 📘 [完整使用指南](docs/usage-guide.md)
- 🔧 [故障排查](docs/troubleshooting.md)
- 📋 [实施计划](design/implementation-plan.md)
- 📊 [开发进度](PROGRESS.md)

### 快速示例

```bash
# 1. 捕获研究笔记
python -m ai_reiner.cli capture research.txt --type research

# 2. 记录 Bug 修复
python -m ai_reiner.cli capture bug_report.txt --type issue --topic "登录失败"

# 3. 保存架构讨论
python -m ai_reiner.cli capture design.txt --type design

# 4. 从剪贴板快速捕获
pbpaste | python -m ai_reiner.cli capture - --type research
```

---

## 🎯 核心组件

### 1. Refiner Server（后端服务）

Python FastAPI 服务，提供 LLM 调用和文档生成功能。

```bash
cd packages/refiner-server/src
python main.py
```

**特性**：
- RESTful API
- 多 LLM Provider 支持
- Jinja2 模板渲染
- 配置管理

### 2. VS Code Extension（编辑器插件）

在 VS Code 中直接捕获对话内容。

```bash
cd packages/vscode-extension
code .
# 按 F5 启动调试
```

**功能**：
- 右键菜单捕获
- 剪贴板捕获
- 自动采集上下文
- 进度通知

### 3. Reiner CLI（命令行工具）

强大的命令行工具，支持管道和脚本集成。

```bash
conda activate ai-reiner
python -m ai_reiner.cli capture chat.txt
```

**特性**：
- 文件/管道输入
- 自动类型检测
- 配置管理
- 美化输出

---

## 🏗️ 项目结构

```
AI-Reiner/
├── packages/
│   ├── refiner-server/      # Python 后端服务
│   │   └── src/
│   │       ├── main.py       # FastAPI 应用
│   │       ├── models.py     # 数据模型
│   │       ├── config.py     # 配置管理
│   │       └── services/     # 服务模块
│   │           ├── llm.py      # LLM 调用
│   │           ├── local_llm.py # 本地 LLM
│   │           ├── mock_llm.py  # Mock 测试
│   │           └── template.py  # 模板渲染
│   │
│   ├── vscode-extension/   # VS Code 插件
│   │   ├── src/
│   │   │   └── extension.ts # 主入口
│   │   └── package.json
│   │
│   └── refiner-cli/          # CLI 工具
│       ├── src/
│       │   └── ai_reiner/
│       │       ├── cli.py      # 命令行接口
│       │       ├── client.py  # API 客户端
│       │       ├── config.py  # 配置管理
│       │       └── parser.py  # 输入解析
│       └── pyproject.toml
│
├── scripts/                  # 工具脚本
│   ├── install.sh           # 一键安装
│   ├── start-server.sh      # 启动服务器
│   └── test-api-flow.sh     # API 测试
│
├── docs/                     # 文档
│   ├── usage-guide.md       # 使用指南
│   ├── troubleshooting.md  # 故障排查
│   └── local-llm.md        # 本地 LLM 说明
│
├── design/                  # 设计文档
│   ├── v1.0.0.md           # 产品设计
│   └── implementation-plan.md # 实施计划
│
├── PROGRESS.md              # 开发进度
└── README.md                # 本文件
```

---

## ⚙️ 配置

### 环境要求

- Python 3.8+
- Node.js 18+ (VS Code 插件开发)
- Conda/Miniconda

### 快速配置

```bash
# 1. 创建 conda 环境
conda create -n ai-reiner python=3.11 -y
conda activate ai-reiner

# 2. 安装依赖
pip install fastapi uvicorn anthropic openai jinja2 pydantic

# 3. 配置环境变量
cat >> ~/.bashrc << 'EOF'
# AI Reiner 配置
export REFINER_SERVER_URL="http://localhost:7654"
export REFINER_LLM_PROVIDER="local"
EOF
source ~/.bashrc
```

### 配置文件

位置：`~/.refiner/config.yaml`

```yaml
server:
  url: "http://localhost:7654"
  timeout: 120

defaults:
  type: "research"
  output_dir: "~/AI_Knowledge"

llm:
  provider: "local"
  local_model_path: "~/.refiner/models/Qwen/Qwen2.5-3B-Instruct-GGUF/qwen2.5-3b-instruct-q4_k_m.gguf"
```

---

## 🎨 使用示例

### 示例 1：捕获研究笔记

**输入** (`notes.txt`):
```
User: Redis 和 Memcached 的区别是什么？
Assistant: 主要区别：
1. 数据结构：Redis 支持更丰富的数据结构
2. 持久化：Redis 可持久化到磁盘
3. 线程安全：Redis 是单线程的
```

**命令**：
```bash
python -m ai_reiner.cli capture notes.txt --type research
```

**输出** (`~/AI_Knowledge/2026-03/notes-research.md`):
```markdown
---
title: "Redis 和 Memcached 的区别"
date: "2026-03-23T00:15:00"
tags: ["research", "notes"]
type: "Research"
---

## 1. 核心摘要

本文讨论了 Redis 和 Memcached 的主要区别...

## 2. 关键要点

- Redis 支持更丰富的数据结构（字符串、列表、集合、哈希等）
- Redis 支持持久化，可以将数据保存到磁盘
- Redis 采用单线程模型，避免锁竞争
- Memcached 仅支持简单的键值存储...
```

### 示例 2：问题排查记录

**命令**：
```bash
python -m ai_reiner.cli capture bug_report.txt --type issue
```

### 示例 3：架构设计文档

**命令**：
```bash
python -m ai_reiner.cli capture architecture.txt --type design
```

---

## 🔧 开发

### 运行测试

```bash
# API 测试
bash scripts/test-api-flow.sh

# CLI 工具测试
cd packages/refiner-cli
pytest tests/

# VS Code 插件测试
cd packages/vscode-extension
npm test
```

### 代码结构

- **后端**：Python 3.11 + FastAPI
- **插件**：TypeScript + VS Code Extension API
- **CLI**：Python + Click

---

## 📊 进度

| 阶段 | 版本 | 状态 | 完成度 |
|------|------|------|--------|
| 技术验证 | v0.1 | ✅ | 100% |
| VS Code 插件 | v0.5 | ✅ | 85% |
| CLI 工具 | v1.0 | ✅ | 90% |
| 功能增强 | v1.5 | ⏳ | 0% |
| 企业版 | v2.0 | ⏳ | 0% |

详见 [PROGRESS.md](PROGRESS.md)

---

## 🤝 贡献

欢迎贡献！请查看：
- [实施计划](design/implementation-plan.md)
- [开发进度](PROGRESS.md)

---

## 📄 许可证

ISC License

---

## 🙏 致谢

本项目使用以下优秀技术：

- [FastAPI](https://fastapi.tiangolo.com/)
- [Qwen2.5](https://github.com/QwenLM/Qwen2.5) 本地 LLM
- [llama-cpp-python](https://github.com/abetlen/llama-cpp-python)
- [VS Code Extension API](https://code.visualstudio.com/api)

---

**项目状态**：活跃开发中 🚀

**最后更新**：2026-03-23
