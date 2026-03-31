# AI Reiner 文档索引

> 本目录包含 AI Reiner 项目的所有用户文档。

## v1.5 新功能 (2026-03-31)

- [多 LLM 提供商支持](../packages/refiner-server/README.md#llm-提供商) - 支持 Anthropic、OpenAI、DeepSeek、本地模型
- [运行时提供商切换](../docs/usage-guide.md#v15-新功能) - 无需重启即可切换 LLM
- [模板管理](../docs/usage-guide.md#v15-新功能) - 创建和编辑自定义模板
- [去重与关联](../docs/usage-guide.md#v15-新功能) - 相似文档检测和关联
- [WebSocket 实时进度](../docs/usage-guide.md#v15-新功能) - 实时查看处理进度

## 快速开始

| 文档 | 说明 | 适合 |
|------|------|------|
| [快速参考卡](QUICK_REFERENCE.md) | 常用命令和快速查找 | 所有用户 |
| [使用指南](usage-guide.md) | 完整功能使用说明 | 新用户 |
| [本地 LLM 配置](local-llm.md) | 本地模型说明和配置 | 想用本地模型 |
| [本地 LLM 安装](local-llm-setup.md) | 模型下载和安装步骤 | 首次安装 |
| [故障排查](troubleshooting.md) | 常见问题和解决方案 | 遇到问题时 |

---

## 按场景查找

### 首次使用

1. 阅读 [使用指南](usage-guide.md) 了解系统架构
2. 运行 `bash scripts/install.sh` 安装环境
3. 运行 `bash scripts/start-server.sh local` 启动服务
4. 参考 [快速参考卡](QUICK_REFERENCE.md) 开始使用

### 使用本地 LLM

1. 阅读 [本地 LLM 配置](local-llm.md) 了解模型要求
2. 按照 [本地 LLM 安装](local-llm-setup.md) 下载模型
3. 运行 `bash scripts/start-server.sh local` 启动服务

### 遇到问题

1. 查看 [故障排查](troubleshooting.md) 寻找解决方案
2. 运行 `python -m ai_reiner.cli status` 检查服务状态
3. 查看日志文件 `~/.refiner/logs/refiner.log`

---

## 其他文档

- 项目根目录 [README.md](../README.md) - 项目概述
- [PROGRESS.md](../PROGRESS.md) - 开发进度
- [design/](../design/) - 设计文档目录

---

**更新时间**: 2026-03-31
