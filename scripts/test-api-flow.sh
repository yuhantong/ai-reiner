#!/bin/bash
# 测试完整的 API 流程（使用 Mock LLM）

echo "=== AI Reiner API 流程测试 ==="
echo ""

# 激活环境
source ~/miniconda3/bin/activate ai-reiner

# 启动服务器
echo "1. 启动服务器..."
cd /home/ubuntu/code/AI-Reiner/packages/refiner-server/src
python main.py &
SERVER_PID=$!

# 等待服务器启动
sleep 5

# 测试 health
echo ""
echo "2. 测试健康检查..."
curl -s http://localhost:7654/health | python -m json.tool

# 捕获对话
echo ""
echo "3. 捕获对话..."
CAPTURE_RESPONSE=$(curl -s -X POST http://localhost:7654/api/v1/capture \
  -H "Content-Type: application/json" \
  -d '{
    "source": "cli",
    "messages": [
      {"role": "user", "content": "如何优化 Python 列表查找性能？"},
      {"role": "assistant", "content": "可以使用字典或集合来优化。列表查找是 O(n)，而字典和集合的查找是 O(1)。"}
    ],
    "context": {
      "workspace": "test-project",
      "active_file": "main.py",
      "git_branch": "main"
    },
    "type": "issue",
    "topic": "Python 性能优化"
  }')

echo "$CAPTURE_RESPONSE" | python -m json.tool
CAPTURE_ID=$(echo "$CAPTURE_RESPONSE" | python -c "import sys, json; print(json.load(sys.stdin)['id'])")
echo ""
echo "Capture ID: $CAPTURE_ID"

# 归纳对话
echo ""
echo "4. 归纳对话..."
REFINE_RESPONSE=$(curl -s -X POST http://localhost:7654/api/v1/refine \
  -H "Content-Type: application/json" \
  -d "{\"capture_id\": \"$CAPTURE_ID\"}")

echo "$REFINE_RESPONSE" | python -m json.tool

# 显示生成的 Markdown 文件路径
MARKDOWN_PATH=$(echo "$REFINE_RESPONSE" | python -c "import sys, json; print(json.load(sys.stdin).get('markdown_path', 'N/A'))")
echo ""
echo "5. Markdown 文件: $MARKDOWN_PATH"

if [ "$MARKDOWN_PATH" != "N/A" ] && [ -f "$MARKDOWN_PATH" ]; then
    echo ""
    echo "=== 生成的内容预览 ==="
    head -30 "$MARKDOWN_PATH"
fi

# 清理
echo ""
echo "6. 清理..."
kill $SERVER_PID 2>/dev/null

echo ""
echo "=== 测试完成 ==="
