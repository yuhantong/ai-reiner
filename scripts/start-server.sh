#!/bin/bash
# AI Reiner 服务器启动脚本
# 用法: ./start-server.sh [mock|local|anthropic|openai]

set -e

# 激活 conda 环境
source ~/miniconda3/bin/activate ai-reiner

# 进入服务器目录
cd /home/ubuntu/code/AI-Reiner/packages/refiner-server/src

# 获取启动模式
MODE=${1:-local}

echo "=== AI Reiner 服务器启动 ==="
echo ""
echo "启动模式: $MODE"
echo ""

# 根据模式设置环境变量
case $MODE in
    mock)
        export REFINER_LLM_PROVIDER=mock
        echo "✓ 使用 Mock LLM (快速测试，无需模型)"
        ;;
    local)
        export REFINER_LLM_PROVIDER=local
        export REFINER_LOCAL_MODEL_PATH=/home/ubuntu/.refiner/models/Qwen/Qwen2.5-3B-Instruct-GGUF/qwen2.5-3b-instruct-q4_k_m.gguf
        echo "✓ 使用本地 LLM (Qwen2.5-3B-Instruct)"
        echo "  模型路径: ~/.refiner/models/Qwen/Qwen2.5-3B-Instruct-GGUF/qwen2.5-3b-instruct-q4_k_m.gguf"
        ;;
    anthropic)
        export REFINER_LLM_PROVIDER=anthropic
        echo "✓ 使用 Anthropic Claude API"
        echo "  需要: ANTHROPIC_API_KEY 环境变量"
        ;;
    openai)
        export REFINER_LLM_PROVIDER=openai
        echo "✓ 使用 OpenAI GPT API"
        echo "  需要: OPENAI_API_KEY 环境变量"
        ;;
    *)
        echo "错误: 未知的模式 '$MODE'"
        echo ""
        echo "用法: $0 [mock|local|anthropic|openai]"
        echo ""
        echo "示例:"
        echo "  $0 mock    # 快速测试"
        echo "  $0 local   # 本地 LLM"
        echo "  $0 anthropic  # Claude API"
        echo "  $0 openai      # GPT API"
        exit 1
        ;;
esac

echo ""
echo "服务器配置:"
echo "  - 地址: http://localhost:7654"
echo "  - 输出: ~/AI_Knowledge/"
echo ""
echo "正在启动服务器..."
echo ""

# 启动服务器
python main.py
