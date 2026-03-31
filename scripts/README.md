# AI Reiner 脚本说明

本目录包含 AI Reiner 项目的各种管理和测试脚本。

## 快速开始

```bash
# 一键安装（用户）
bash scripts/install.sh

# 启动服务器
bash scripts/start-server.sh local
```

---

## 安装与设置

| 脚本 | 用途 | 使用者 |
|------|------|--------|
| `install.sh` | 一键安装 conda 环境和依赖 | 用户 |
| `setup.sh` | 开发环境完整设置 | 开发者 |
| `download-model.sh` | 下载本地 LLM 模型 | 用户/开发者 |

---

## 服务器管理

| 脚本 | 用途 | 示例 |
|------|------|------|
| `start-server.sh` | 启动后端服务 | `./start-server.sh local` |
| `stop-server.sh` | 停止后端服务 | `./stop-server.sh` |
| `restart-server.sh` | 重启后端服务 | `./restart-server.sh` |
| `start-local.sh` | 启动本地模式 | `./start-local.sh` |

### 服务器模式

- `local` - 使用本地 Qwen2.5-3B 模型（推荐）
- `mock` - 使用 Mock 模式（快速测试）
- `anthropic` - 使用 Claude API
- `openai` - 使用 GPT API

---

## 测试脚本

| 脚本 | 测试内容 |
|------|----------|
| `test-api-flow.sh` | API 完整流程测试 |
| `test-cli.sh` | CLI 工具测试 |
| `test-local-llm.sh` | 本地 LLM 功能测试 |
| `test-vscode-extension.sh` | VS Code 插件测试 |

### 运行所有测试

```bash
# 按顺序运行所有测试
bash scripts/test-api-flow.sh
bash scripts/test-cli.sh
bash scripts/test-local-llm.sh
bash scripts/test-vscode-extension.sh
```

---

## 开发工具

| 脚本 | 用途 |
|------|------|
| `start-vscode-test.sh` | 启动 VS Code 插件调试环境 |

---

## 目录说明

```
scripts/
├── README.md                    # 本文件
├── install/                     # 安装相关（未来扩展）
├── server/                      # 服务器管理（未来扩展）
├── tests/                       # 测试脚本（未来扩展）
├── tools/                       # 开发工具（未来扩展）
```

---

## 常见问题

### 端口被占用

```bash
# 修改端口
export REFINER_PORT=7655
bash scripts/start-server.sh local
```

### 模型下载失败

```bash
# 手动下载模型
bash scripts/download-model.sh
```

### 查看服务器状态

```bash
# 检查服务是否运行
curl http://localhost:7654/health
```

---

**更新时间**: 2026-03-31
