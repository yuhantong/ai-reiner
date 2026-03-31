#!/bin/bash
# AI Reiner 服务器停止脚本
# 用法: ./stop-server.sh [--force]

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 解析参数
FORCE=false
if [[ "$1" == "--force" ]]; then
    FORCE=true
fi

echo "=== AI Reiner 服务器停止 ==="
echo ""

# 查找服务器进程
# 匹配 python main.py 在 refiner-server 目录下
PIDS=$(pgrep -f "python.*main.py" | grep -v grep || true)

if [ -z "$PIDS" ]; then
    echo -e "${YELLOW}未发现运行中的 AI Reiner 服务器${NC}"
    echo ""
    echo "可能的原因:"
    echo "  - 服务器未启动"
    echo "  - 服务器已停止"
    echo "  - 进程名称不匹配"
    echo ""
    echo "检查进程:"
    pgrep -af "python" | grep -i reiner || echo "  (没有找到相关进程)"
    exit 0
fi

# 显示找到的进程
echo "发现运行中的服务器进程:"
pgrep -af "python.*main.py" | grep -v grep | while read line; do
    echo "  PID: $(echo $line | awk '{print $1}')"
    echo "  命令: $(echo $line | cut -d' ' -f3-)"
    echo ""
done

# 优雅停止函数
graceful_stop() {
    local pid=$1
    echo -e "${YELLOW}正在优雅停止服务器 (PID: $pid)...${NC}"

    # 发送 SIGTERM 信号
    kill -TERM $pid 2>/dev/null || true

    # 等待进程结束 (最多 10 秒)
    local count=0
    local max_wait=10

    while kill -0 $pid 2>/dev/null && [ $count -lt $max_wait ]; do
        sleep 1
        count=$((count + 1))
        echo -n "."
    done

    echo ""

    # 检查是否已停止
    if kill -0 $pid 2>/dev/null; then
        return 1  # 仍在运行
    else
        return 0  # 已停止
    fi
}

# 强制停止函数
force_stop() {
    local pid=$1
    echo -e "${RED}强制停止服务器 (PID: $pid)...${NC}"
    kill -KILL $pid 2>/dev/null || true
    sleep 1
}

# 停止所有找到的进程
STOPPED_COUNT=0
FAILED_COUNT=0

for pid in $PIDS; do
    echo ""
    if [ "$FORCE" = true ]; then
        force_stop $pid
    else
        if graceful_stop $pid; then
            echo -e "${GREEN}✓ 服务器已优雅停止${NC}"
            STOPPED_COUNT=$((STOPPED_COUNT + 1))
        else
            echo -e "${RED}✗ 优雅停止失败，使用强制停止${NC}"
            force_stop $pid
            FAILED_COUNT=$((FAILED_COUNT + 1))
        fi
    fi
done

# 验证所有进程已停止
REMAINING=$(pgrep -f "python.*main.py" | grep -v grep || true)

if [ -z "$REMAINING" ]; then
    echo ""
    echo -e "${GREEN}=== 所有服务器进程已停止 ===${NC}"
    echo ""
    echo "停止的进程: $STOPPED_COUNT"
    [ $FAILED_COUNT -gt 0 ] && echo "强制停止: $FAILED_COUNT"
    exit 0
else
    echo ""
    echo -e "${RED}=== 警告: 部分进程仍在运行 ===${NC}"
    echo ""
    echo "剩余进程:"
    pgrep -af "python.*main.py" | grep -v grep
    echo ""
    echo "可以使用以下命令强制停止:"
    echo "  $0 --force"
    exit 1
fi
