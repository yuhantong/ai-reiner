#!/bin/bash
# 快速启动 VS Code 插件测试

echo "=== AI Reiner VS Code 插件测试 ==="
echo ""

# 检查服务器状态
echo "1. 检查服务器状态..."
if curl -s http://localhost:7654/health > /dev/null 2>&1; then
    echo "✅ 服务器正在运行"
    curl -s http://localhost:7654/health | python -m json.tool
else
    echo "❌ 服务器未运行"
    echo ""
    echo "请先启动服务器："
    echo "  cd /home/ubuntu/code/AI-Reiner/packages/refiner-server/src"
    echo "  source ~/miniconda3/bin/activate ai-reiner"
    echo "  REFINER_LLM_PROVIDER=mock python main.py"
    exit 1
fi

echo ""
echo "2. 打开 VS Code 插件项目..."
cd /home/ubuntu/code/AI-Reiner/packages/vscode-extension

echo "✅ 项目目录: $(pwd)"
echo ""
echo "3. 接下来的步骤："
echo "   - VS Code 将自动打开"
echo "   - 按 F5 启动扩展调试"
echo "   - 在新窗口中测试捕获功能"
echo ""
echo "测试内容："
echo '   User: 如何优化 Python 列表查找性能？'
echo '   Assistant: 可以使用字典或集合来优化。'
echo ""
echo "======================================"

# 打开 VS Code
code .
