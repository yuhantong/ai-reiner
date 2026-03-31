#!/bin/bash
# 测试本地 LLM 服务

echo "=== AI Reiner 本地 LLM 测试 ==="
echo ""

# 激活 conda 环境
source ~/miniconda3/bin/activate ai-reiner

# 进入项目目录
cd /home/ubuntu/code/AI-Reiner/packages/refiner-server/src

# 测试 1: 导入检查
echo "测试 1: 检查 llama-cpp-python 是否安装"
python -c "from llama_cpp import Llama; print('✓ llama-cpp-python 已安装')" 2>/dev/null || echo "✗ llama-cpp-python 未安装"
echo ""

# 测试 2: 模型文件检查
echo "测试 2: 检查模型文件"
MODEL_PATH="$HOME/.refiner/models/qwen2.5-3b-instruct-q4_k_m.gguf"
if [ -f "$MODEL_PATH" ]; then
    SIZE=$(du -h "$MODEL_PATH" | cut -f1)
    echo "✓ 模型文件存在: $MODEL_PATH ($SIZE)"
else
    echo "✗ 模型文件不存在: $MODEL_PATH"
    echo ""
    echo "请运行模型下载脚本:"
    echo "  bash /home/ubuntu/code/AI-Reiner/scripts/download-model.sh"
    exit 1
fi
echo ""

# 测试 3: LLM 服务测试
echo "测试 3: 测试 LLM 服务"
python << 'EOF'
import sys
sys.path.insert(0, '.')

try:
    from services.local_llm import get_local_llm_service
    print("✓ 本地 LLM 服务导入成功")

    # 尝试加载模型
    service = get_local_llm_service()
    model = service._load_model()
    print("✓ 模型加载成功")

    # 简单测试
    import json
    output = model("Hello, how are you?", max_tokens=20)
    response = output['choices'][0]['text']
    print(f"✓ 模型推理测试成功")
    print(f"  响应: {response[:100]}...")

except Exception as e:
    print(f"✗ 测试失败: {str(e)}")
    sys.exit(1)
EOF

echo ""
echo "=== 测试完成 ==="
