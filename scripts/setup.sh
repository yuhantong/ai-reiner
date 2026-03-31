#!/bin/bash
# AI Reiner 开发环境快速设置脚本
#
# 使用方法: bash scripts/setup.sh

set -e  # 遇到错误立即退出

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 打印函数
print_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 检查 conda 是否安装
check_conda() {
    print_info "检查 Conda 是否安装..."
    if ! command -v conda &> /dev/null; then
        print_error "Conda 未安装，请先安装 Miniconda 或 Anaconda"
        echo "安装地址: https://docs.conda.io/en/latest/miniconda.html"
        exit 1
    fi
    print_info "Conda 已安装: $(conda --version)"
}

# 创建 conda 环境
create_conda_env() {
    print_info "创建 Conda 环境 'ai-reiner'..."

    if conda env list | grep -q "^ai-reiner "; then
        print_warn "环境 'ai-reiner' 已存在"
        read -p "是否删除并重新创建? (y/N): " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            conda env remove -n ai-reiner -y
            conda env create -f environment.yml
        else
            print_info "更新现有环境..."
            conda env update -f environment.yml --prune
        fi
    else
        conda env create -f environment.yml
    fi

    print_info "Conda 环境创建完成"
}

# 配置环境变量
setup_env_file() {
    print_info "配置环境变量..."

    if [ ! -f .env ]; then
        cp .env.example .env
        print_warn "已创建 .env 文件，请填写你的 API 密钥"
        print_warn "编辑 .env 文件并设置 ANTHROPIC_API_KEY"
        echo ""
        echo "示例:"
        echo "  ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxx"
        echo ""
        read -p "按 Enter 继续..."
    else
        print_info ".env 文件已存在"
    fi
}

# 创建目录结构
create_directories() {
    print_info "创建项目目录结构..."

    mkdir -p packages/refiner-server/{src,templates,tests}
    mkdir -p packages/vscode-extension
    mkdir -p design
    mkdir -p docs
    mkdir -p scripts

    print_info "目录结构创建完成"
}

# 安装 Node.js 依赖
install_node_deps() {
    print_info "检查 Node.js..."

    if ! command -v node &> /dev/null; then
        print_warn "Node.js 未安装，跳过 Node 依赖安装"
        return
    fi

    print_info "Node.js 版本: $(node --version)"

    if [ -f packages/vscode-extension/package.json ]; then
        print_info "安装 VS Code 插件依赖..."
        cd packages/vscode-extension
        pnpm install || npm install
        cd ../..
    fi
}

# 全局工具安装
install_global_tools() {
    print_info "检查全局工具..."

    # VS Code Extension Manager
    if ! command -v vsce &> /dev/null; then
        print_warn "vsce 未安装，安装中..."
        npm install -g @vscode/vsce
    else
        print_info "vsce 已安装: $(vsce --version)"
    fi

    # pnpm
    if ! command -v pnpm &> /dev/null; then
        print_warn "pnpm 未安装，安装中..."
        npm install -g pnpm
    else
        print_info "pnpm 已安装: $(pnpm --version)"
    fi
}

# Git 配置
setup_git() {
    print_info "配置 Git..."

    if [ -d .git ]; then
        print_info "Git 仓库已初始化"
    else
        read -p "是否初始化 Git 仓库? (y/N): " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            git init
            git add .
            git commit -m "chore: initial commit"
            print_info "Git 仓库初始化完成"
        fi
    fi

    # 检查 .gitignore
    if ! grep -q ".env" .gitignore 2>/dev/null; then
        cat > .gitignore << 'EOF'
# Environment
.env
.venv/
venv/

# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# OS
.DS_Store
Thumbs.db

# Refiner
~/.refiner/
~/AI_Knowledge/

# Logs
*.log
EOF
        print_info "已创建 .gitignore"
    fi
}

# 打印下一步操作
print_next_steps() {
    echo ""
    echo "=========================================="
    print_info "开发环境设置完成！"
    echo "=========================================="
    echo ""
    echo "下一步操作:"
    echo ""
    echo "1. 激活 Conda 环境:"
    echo "   ${GREEN}conda activate ai-reiner${NC}"
    echo ""
    echo "2. 编辑 .env 文件，设置你的 API 密钥:"
    echo "   ${GREEN}nano .env${NC}  或  ${GREEN}code .env${NC}"
    echo ""
    echo "3. 启动开发服务器:"
    echo "   ${GREEN}cd packages/refiner-server${NC}"
    echo "   ${GREEN}python src/main.py${NC}"
    echo ""
    echo "4. 在新终端启动 VS Code 插件开发:"
    echo "   ${GREEN}cd packages/vscode-extension${NC}"
    echo "   ${GREEN}pnpm run watch${NC}"
    echo ""
    echo "需要帮助? 查看设计文档:"
    echo "   ${GREEN}cat design/v1.0.0.md${NC}"
    echo ""
}

# 主函数
main() {
    echo "=========================================="
    echo "  AI Reiner 开发环境设置"
    echo "=========================================="
    echo ""

    check_conda
    create_conda_env
    setup_env_file
    create_directories
    install_global_tools
    install_node_deps
    setup_git
    print_next_steps
}

# 运行主函数
main
