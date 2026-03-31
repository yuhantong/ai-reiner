#!/bin/bash
# 本地模型下载脚本

set -e

# 颜色
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${GREEN}AI Reiner - 本地模型下载${NC}"
echo ""

# 创建模型目录
MODEL_DIR="$HOME/.refiner/models"
mkdir -p "$MODEL_DIR"

echo -e "${YELLOW}模型将下载到: $MODEL_DIR${NC}"
echo ""

# 模型列表
echo "可选模型："
echo "1. Qwen2.5-3B-Instruct (Q4_K_M, 约 2GB) - 推荐"
echo "2. Qwen2.5-7B-Instruct (Q4_K_M, 约 4.5GB)"
echo "3. Phi-3-mini-4k-instruct (Q4_K_M, 约 2.5GB)"
echo ""

read -p "选择模型 (1-3): " choice

case $choice in
  1)
    MODEL_URL="https://hf-mirror.com/h2oai/qwen2.5-3b-instruct-gguf/resolve/main/qwen2.5-3b-instruct-q4_k_m.gguf"
    MODEL_NAME="qwen2.5-3b-instruct-q4_k_m.gguf"
    ;;
  2)
    MODEL_URL="https://hf-mirror.com/Qwen/Qwen2.5-7B-Instruct-GGUF/resolve/main/qwen2.5-7b-instruct-q4_k_m.gguf"
    MODEL_NAME="qwen2.5-7b-instruct-q4_k_m.gguf"
    ;;
  3)
    MODEL_URL="https://hf-mirror.com/microsoft/Phi-3-mini-4k-instruct-gguf/resolve/main/Phi-3-mini-4k-instruct-q4_k_m.gguf"
    MODEL_NAME="Phi-3-mini-4k-instruct-q4_k_m.gguf"
    ;;
  *)
    echo -e "${YELLOW}无效选择，使用默认模型 (Qwen2.5-3B)${NC}"
    MODEL_URL="https://hf-mirror.com/h2oai/qwen2.5-3b-instruct-gguf/resolve/main/qwen2.5-3b-instruct-q4_k_m.gguf"
    MODEL_NAME="qwen2.5-3b-instruct-q4_k_m.gguf"
    ;;
esac

echo ""
echo -e "${GREEN}开始下载 $MODEL_NAME ...${NC}"
echo ""

# 下载模型
curl -L -o "$MODEL_DIR/$MODEL_NAME" "$MODEL_URL"

echo ""
echo -e "${GREEN}模型下载完成！${NC}"
echo ""
echo "模型路径: $MODEL_DIR/$MODEL_NAME"
echo ""
echo "请在 .env 文件中设置:"
echo "REFINER_LLM_PROVIDER=local"
echo "REFINER_LOCAL_MODEL_PATH=$MODEL_DIR/$MODEL_NAME"
