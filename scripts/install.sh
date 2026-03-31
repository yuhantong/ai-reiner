#!/bin/bash
# AI Reiner 一键安装脚本
# 用法: ./install.sh

set -e

echo "=== AI Reiner 安装脚本 ==="
echo ""

# 检查 conda
if ! command -v conda &> /dev/null; then
    echo "❌ 错误: 未找到 conda"
    echo "请先安装 Miniconda 或 Anaconda"
    echo "下载地址: https://docs.conda.io/en/latest/miniconda.html"
    exit 1
fi

echo "✓ 找到 conda"
echo ""

# 检查环境是否存在
if conda env list | grep -q "^ai-reiner "; then
    echo "⚠️  conda 环境 'ai-reiner' 已存在"
    read -p "是否删除并重新创建? (y/N) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        conda env remove -n ai-reiner -y
        echo "✓ 已删除旧环境"
    else
        echo "使用现有环境"
    fi
else
    echo "✓ 将创建新的 conda 环境"
fi

echo ""
echo "创建 conda 环境 'ai-reiner' (Python 3.11)..."
conda create -n ai-reiner python=3.11 -y

echo ""
echo "激活环境..."
source ~/miniconda3/bin/activate ai-reiner

echo ""
echo "安装 Python 依赖..."
pip install -q \
    fastapi \
    uvicorn[standard] \
    anthropic \
    openai \
    jinja2 \
    pydantic \
    pydantic-settings \
    python-dotenv \
    pyyaml \
    aiofiles \
    llama-cpp-python \
    click \
    requests \
    rich \
    pytest

echo ""
echo "安装 CLI 工具..."
cd /home/ubuntu/code/AI-Reiner/packages/refiner-cli
pip install -e . -q

echo ""
echo "安装 VS Code 插件依赖..."
cd /home/ubuntu/code/AI-Reiner/packages/vscode-extension
npm install --registry=https://registry.npmmirror.com -q

echo ""
echo "编译 TypeScript..."
npm run compile -q

echo ""
echo "创建配置文件..."
mkdir -p ~/.refiner/templates
mkdir -p ~/.refiner/logs
mkdir -p ~/AI_Knowledge

if [ ! -f ~/.refiner/config.yaml ]; then
    cat > ~/.refiner/config.yaml << 'EOF'
# AI Reiner 配置文件

server:
  url: "http://localhost:7654"
  timeout: 120

defaults:
  type: "research"
  output_dir: "~/AI_Knowledge"
  auto_open: false

capture:
  auto_detect_type: true
  include_metadata: true

display:
  show_progress: true
  color_output: true
EOF
    echo "✓ 创建配置文件: ~/.refiner/config.yaml"
fi

echo ""
echo "=== 安装完成！==="
echo ""
echo "快速开始:"
echo ""
echo "1. 启动服务器:"
echo "   bash /home/ubuntu/code/AI-Reiner/scripts/start-server.sh local"
echo ""
echo "2. 使用 CLI 工具:"
echo "   conda activate ai-reiner"
echo "   python -m ai_reiner.cli status"
echo ""
echo "3. 测试 API:"
echo "   bash /home/ubuntu/code/AI-Reiner/scripts/test-api-flow.sh"
echo ""
echo "4. 查看 README:"
echo "   cat /home/ubuntu/code/AI-Reiner/README.md"
echo ""
