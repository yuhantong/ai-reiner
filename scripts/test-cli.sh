#!/bin/bash
# 测试 CLI 工具的完整功能

echo "=== AI Reiner CLI 测试 ==="
echo ""

# 激活环境
source ~/miniconda3/bin/activate ai-reiner

# 1. 测试 help
echo "1️⃣ 测试帮助信息..."
python -m ai_reiner.cli --help | head -15
echo ""

# 2. 测试 status
echo "2️⃣ 测试服务器状态..."
python -m ai_reiner.cli status
echo ""

# 3. 测试 capture
echo "3️⃣ 测试捕获功能..."
cat > /tmp/test_cli.txt << 'EOF'
User: 我需要设计一个 RESTful API
Assistant: 建议使用以下设计原则：
1. 使用名词而不是动词（/users 而不是 /getUsers）
2. 使用 HTTP 方法（GET, POST, PUT, DELETE）
3. 返回适当的 HTTP 状态码
4. 使用 JSON 格式
5. 实现分页和过滤
EOF

echo "输入文件："
cat /tmp/test_cli.txt
echo ""
echo "执行 capture..."
python -m ai_reiner.cli capture /tmp/test_cli.txt --type design --topic "API 设计"
echo ""

echo "=== 测试完成 ==="
