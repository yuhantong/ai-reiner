#!/bin/bash
# 使用本地 LLM 启动 AI Reiner 服务器

set -e

# 颜色
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${GREEN}=== AI Reiner 本地 LLM 启动 ===${NC}"
echo ""

# 激活 conda 环境
source ~/miniconda3/bin/activate ai-reiner

# 检查模型
MODEL_PATH="$HOME/.refiner/models/qwen2.5-3b-instruct-q4_k_m.gguf"
if [ ! -f "$MODEL_PATH" ]; then
    echo -e "${YELLOW}模型文件不存在，开始下载...${NC}"
    bash /home/ubuntu/code/AI-Reiner/scripts/download-model.sh
fi

# 设置环境变量
export REFINER_LLM_PROVIDER=local
export REFINER_LOCAL_MODEL_PATH="$MODEL_PATH"

echo ""
echo -e "${GREEN}配置:${NC}"
echo "  Provider: local"
echo "  Model: $MODEL_PATH"
echo ""

# 启动服务器
cd /home/ubuntu/code/AI-Reiner/packages/refiner-server
python src/main.py
