#!/bin/bash
# 直接测试 VS Code 插件 API 调用（无需 F5 调试）

echo "=== AI Reiner API 端到端测试 ==="
echo ""
echo "此脚本直接测试服务器功能，无需启动 VS Code 调试"
echo ""

# 1. 测试服务器健康
echo "1️⃣ 测试服务器健康..."
HEALTH=$(curl -s http://localhost:7654/health)
if [ $? -eq 0 ]; then
    echo "✅ 服务器运行正常"
    echo "$HEALTH" | python -m json.tool
else
    echo "❌ 服务器未运行"
    exit 1
fi

echo ""
echo "2️⃣ 捕获对话..."

# 2. 捕获对话
CAPTURE_RESPONSE=$(curl -s -X POST http://localhost:7654/api/v1/capture \
  -H "Content-Type: application/json" \
  -d '{
    "source": "vscode",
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
CAPTURE_ID=$(echo "$CAPTURE_RESPONSE" | python -c "import sys, json; print(json.load(sys.stdin)['id'])" 2>/dev/null)

if [ -z "$CAPTURE_ID" ]; then
    echo "❌ 捕获失败"
    exit 1
fi

echo ""
echo "✅ Capture ID: $CAPTURE_ID"

echo ""
echo "3️⃣ 归纳对话..."

# 3. 归纳对话
REFINE_RESPONSE=$(curl -s -X POST http://localhost:7654/api/v1/refine \
  -H "Content-Type: application/json" \
  -d "{\"capture_id\": \"$CAPTURE_ID\"}")

echo "$REFINE_RESPONSE" | python -m json.tool

MARKDOWN_PATH=$(echo "$REFINE_RESPONSE" | python -c "import sys, json; data=json.load(sys.stdin); print(data.get('markdown_path', 'N/A'))" 2>/dev/null)

echo ""
echo "4️⃣ 生成的 Markdown 文件："
echo "   路径: $MARKDOWN_PATH"

if [ "$MARKDOWN_PATH" != "N/A" ] && [ -f "$MARKDOWN_PATH" ]; then
    echo ""
    echo "📄 文件内容预览："
    echo "================================"
    head -30 "$MARKDOWN_PATH"
    echo "================================"
    echo ""
    echo "✅ 测试成功！"
    echo "📂 完整文件：$MARKDOWN_PATH"
else
    echo "⚠️  Markdown 文件未生成"
fi

echo ""
echo "================================"
echo "测试完成"
echo "================================"
