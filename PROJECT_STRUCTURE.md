# AI Reiner 项目结构

> 本文档描述 AI Reiner 项目的完整目录结构和各文件用途。

## 目录结构概览

```
AI-Reiner/
├── packages/                    # 核心代码包
│   ├── refiner-server/         # 后端服务 (Python/FastAPI)
│   ├── refiner-cli/            # CLI 工具 (Python/Click)
│   └── vscode-extension/       # VS Code 插件 (TypeScript)
│
├── scripts/                     # 管理和测试脚本
│   ├── install.sh              # 一键安装
│   ├── start-server.sh         # 启动服务器
│   ├── stop-server.sh          # 停止服务器
│   ├── restart-server.sh       # 重启服务器
│   └── test-*.sh               # 测试脚本
│
├── docs/                        # 用户文档
│   ├── INDEX.md                # 文档索引
│   ├── QUICK_REFERENCE.md      # 快速参考卡
│   ├── usage-guide.md          # 完整使用指南
│   ├── local-llm.md            # 本地 LLM 说明
│   ├── local-llm-setup.md      # 本地 LLM 安装
│   └── troubleshooting.md      # 故障排查
│
├── design/                      # 设计文档
│   ├── v1.0.0.md               # 产品设计文档
│   └── implementation-plan.md  # 实施计划
│
├── README.md                    # 项目概述
├── PROGRESS.md                  # 开发进度
└── PROJECT_STRUCTURE.md         # 本文件
```

---

## 核心包

### refiner-server/ - 后端服务

```
packages/refiner-server/
├── src/
│   ├── main.py                 # FastAPI 应用入口
│   ├── config.py               # 配置管理
│   ├── models.py               # Pydantic 数据模型
│   ├── database.py             # SQLite 数据库
│   ├── services/
│   │   ├── llm.py              # LLM 调用服务
│   │   ├── local_llm.py        # 本地 LLM (llama-cpp)
│   │   ├── mock_llm.py         # Mock 测试模式
│   │   └── template.py         # Jinja2 模板渲染
│   └── templates/              # Markdown 模板
│       ├── research.md.j2
│       ├── design.md.j2
│       └── issue.md.j2
├── run.sh                      # 启动脚本
├── test_api.sh                 # API 测试
└── requirements.txt            # Python 依赖
```

### refiner-cli/ - CLI 工具

```
packages/refiner-cli/
├── src/
│   └── ai_reiner/
│       ├── cli.py              # Click 命令定义
│       ├── client.py           # API 客户端
│       ├── config.py           # 配置管理
│       ├── parser.py           # 输入解析
│       └── utils.py            # 工具函数
├── scripts/
│   └── reiner.sh               # CLI 快捷启动
└── pyproject.toml              # 项目配置
```

### vscode-extension/ - VS Code 插件

```
packages/vscode-extension/
├── src/
│   └── extension.ts            # 插件入口
├── package.json                # 插件配置
├── CHANGELOG.md                # 变更日志
└── TESTING.md                  # 测试说明
```

---

## 用户数据目录

```
~/.refiner/                     # 配置和数据
├── config.yaml                 # 用户配置
├── models/                     # 本地 LLM 模型
├── data/
│   └── captures.db             # SQLite 数据库
└── logs/
    └── refiner.log             # 运行日志

~/AI_Knowledge/                 # 输出的 Markdown 文档
└── 2026-03/
    ├── 2026-03-31-topic-research.md
    └── 2026-03-31-topic-design.md
```

---

## 脚本说明

### 安装与设置

| 脚本 | 用途 |
|------|------|
| `install.sh` | 一键安装 conda 环境和依赖 |
| `setup.sh` | 开发环境完整设置 |
| `download-model.sh` | 下载本地 LLM 模型 |

### 服务器管理

| 脚本 | 用途 | 参数 |
|------|------|------|
| `start-server.sh` | 启动服务 | `local`/`mock`/`anthropic`/`openai` |
| `stop-server.sh` | 停止服务 | `--force` |
| `restart-server.sh` | 重启服务 | 同上 |

### 测试脚本

| 脚本 | 测试内容 |
|------|----------|
| `test-api-flow.sh` | API 完整流程 |
| `test-cli.sh` | CLI 工具功能 |
| `test-local-llm.sh` | 本地 LLM 调用 |
| `test-vscode-extension.sh` | VS Code 插件 |

---

## 配置文件

### config.yaml (~/.refiner/config.yaml)

```yaml
server:
  url: "http://localhost:7654"
  timeout: 120

llm:
  provider: "local"              # local/anthropic/openai
  local_model_path: "~/.refiner/models/qwen.gguf"

defaults:
  type: "research"               # research/design/issue
  output_dir: "~/AI_Knowledge"
  auto_detect_type: true
```

### 环境变量

```bash
# LLM API Keys
export ANTHROPIC_API_KEY="sk-ant-xxx"
export OPENAI_API_KEY="sk-xxx"

# Server Config
export REFINER_PORT=7654
export REFINER_LOG_LEVEL="INFO"
```

---

## 相关文档

- [README.md](README.md) - 项目概述
- [PROGRESS.md](PROGRESS.md) - 开发进度
- [docs/INDEX.md](docs/INDEX.md) - 文档索引
- [design/v1.0.0.md](design/v1.0.0.md) - 产品设计
- [scripts/README.md](scripts/README.md) - 脚本说明

---

**更新时间**: 2026-03-31
