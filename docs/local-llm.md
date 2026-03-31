# 本地 LLM 使用指南

## 概述

AI Reiner 支持使用本地大语言模型，无需 API key，完全本地化运行。

## 环境要求

| 组件 | 要求 |
|------|------|
| **内存** | 推荐 8GB+ RAM |
| **磁盘** | 约 2-5GB（取决于模型大小） |
| **CPU** | 支持 AVX2 的 x86_64 处理器 |
| **Python** | 3.11+ |

## 快速开始

### 1. 安装依赖

```bash
conda activate ai-reiner
pip install llama-cpp-python
```

### 2. 下载模型

#### 自动下载（推荐）

```bash
bash scripts/download-model.sh
```

#### 手动下载

访问 Hugging Face 下载 GGUF 格式模型：

| 模型 | 大小 | 下载地址 |
|------|------|----------|
| Qwen2.5-3B | ~2GB | [下载](https://hf-mirror.com/h2oai/qwen2.5-3b-instruct-gguf) |
| Phi-3-mini | ~2.5GB | [下载](https://hf-mirror.com/microsoft/Phi-3-mini-4k-instruct-gguf) |

将下载的模型文件放到：`~/.refiner/models/`

### 3. 配置环境

创建或编辑 `.env` 文件：

```bash
# 使用本地 LLM
REFINER_LLM_PROVIDER=local
REFINER_LOCAL_MODEL_PATH=~/.refiner/models/qwen2.5-3b-instruct-q4_k_m.gguf
```

### 4. 启动服务器

```bash
# 方式 1: 使用启动脚本
bash scripts/start-local.sh

# 方式 2: 手动启动
conda activate ai-reiner
export REFINER_LLM_PROVIDER=local
python packages/refiner-server/src/main.py
```

## 测试

### 测试 LLM 服务

```bash
bash scripts/test-local-llm.sh
```

### 测试 API

```bash
# 1. 启动服务器
bash scripts/start-local.sh

# 2. 在新终端测试
curl -X POST http://localhost:7654/api/v1/capture \
  -H "Content-Type: application/json" \
  -d '{
    "source": "cli",
    "messages": [
      {"role": "user", "content": "如何优化 Python 列表查找？"},
      {"role": "assistant", "content": "可以使用字典或集合..."}
    ],
    "context": {
      "workspace": "test"
    },
    "type": "issue"
  }'
```

## 性能参考

| 模型 | 大小 | 内存占用 | 推理速度 |
|------|------|----------|----------|
| Qwen2.5-3B Q4 | ~2GB | ~3GB | ~5-10 tokens/s |
| Phi-3-mini Q4 | ~2.5GB | ~4GB | ~5-10 tokens/s |
| Qwen2.5-7B Q4 | ~4.5GB | ~6GB | ~3-5 tokens/s |

*注：速度取决于 CPU 性能*

## 常见问题

### Q: 模型加载很慢？
A: 首次加载需要将模型读入内存，后续调用会快很多。

### Q: 内存不足？
A: 尝试使用更小的模型（如 Qwen2.5-3B）或量化版本（Q4_K_M）。

### Q: 推理速度慢？
A:
- 使用更小的模型
- 减少 `max_tokens` 参数
- 考虑使用 GPU（需要编译 CUDA 版本的 llama-cpp-python）

### Q: 模型输出质量？
A: 本地小模型适合简单任务，复杂建议建议使用云端 API（Claude/GPT）。

## 进阶配置

### 使用 GPU（需要 CUDA）

```bash
# 卸载 CPU 版本
pip uninstall llama-cpp-python

# 安装 CUDA 版本
CMAKE_ARGS="-DGGML_CUDA=on" pip install llama-cpp-python --no-cache-dir --force-reinstall
```

### 自定义模型参数

在 `.env` 中配置：

```bash
# 模型参数
REFINER_MAX_TOKENS=2048      # 减少可以加快速度
REFINER_TEMPERATURE=0.3      # 降低温度提高稳定性

# 本地 LLM 特定
REFINER_LOCAL_MODEL_PATH=/path/to/model.gguf
REFINER_LOCAL_N_THREADS=8    # CPU 线程数
REFINER_LOCAL_N_CTX=4096      # 上下文窗口大小
```

## 相关文档

- [设计文档](../design/v1.0.0.md)
- [实施计划](../design/implementation-plan.md)
- [服务器 README](../packages/refiner-server/README.md)
