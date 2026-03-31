#!/bin/bash
# AI Reiner 服务器重启脚本
# 用法: ./restart-server.sh [mock|local|anthropic|openai]

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 获取模式
MODE=${1:-local}

echo -e "${BLUE}=== AI Reiner 服务器重启 ===${NC}"
echo ""

# 获取脚本目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# 先停止服务器
echo -e "${YELLOW}步骤 1/2: 停止现有服务器...${NC}"
echo ""
"$SCRIPT_DIR/stop-server.sh" --force

# 等待一下确保端口释放
sleep 2

echo ""
echo -e "${YELLOW}步骤 2/2: 启动服务器 (模式: $MODE)...${NC}"
echo ""

# 启动服务器
"$SCRIPT_DIR/start-server.sh" "$MODE" &
SERVER_PID=$!

# 保存 PID
echo $SERVER_PID > /tmp/ai-reiner-server.pid

# 等待服务器启动
sleep 3

# 检查服务器是否启动成功
if curl -s http://localhost:7654/health > /dev/null 2>&1; then
    echo ""
    echo -e "${GREEN}=== 服务器重启成功 ===${NC}"
    echo ""
    echo "PID: $SERVER_PID"
    echo "模式: $MODE"
    echo "地址: http://localhost:7654"
    echo ""
    echo "使用以下命令查看日志:"
    echo "  tail -f ~/AI_Reiner/packages/refiner-server/src/refiner.log"
    echo ""
    echo "使用以下命令停止服务器:"
    echo "  $SCRIPT_DIR/stop-server.sh"
else
    echo ""
    echo -e "${RED}=== 服务器启动失败 ===${NC}"
    echo "请检查日志文件"
    exit 1
fi
