#!/bin/bash
# AI Reiner CLI 快捷启动脚本

# 激活 conda 环境
source ~/miniconda3/bin/activate ai-reiner

# 运行 CLI
python -m ai_reiner.cli "$@"
