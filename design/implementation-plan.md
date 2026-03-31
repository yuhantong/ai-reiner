# AI Reiner 实施计划

> 基于设计文档 v1.0.0 的分阶段实施方案

---

# 一、实施前准备

## 1.1 环境准备

### 开发环境
- [ ] **Miniconda/Anaconda** (Python 环境管理)
- [ ] **Node.js 18+** (VS Code 插件开发)
- [ ] **pnpm** (推荐的包管理器)
- [ ] **Git** (版本控制)
- [ ] **VS Code** (开发工具)

### API 密钥
- [ ] **Anthropic API Key** ([申请地址](https://console.anthropic.com/))
- [ ] **OpenAI API Key** (备用，[申请地址](https://platform.openai.com/))
- [ ] **DeepSeek API Key** (可选，[申请地址](https://platform.deepseek.com/))

### 账号与平台
- [ ] **GitHub 账号** (代码托管、发布)
- [ ] **VS Code Marketplace 发布账号** ([注册](https://marketplace.visualstudio.com/))
- [ ] **PyPI 账号** (Python 包发布，可选)
- [ ] **npm 账号** (插件发布，可选)

### 工具安装
```bash
# 1. VS Code 扩展开发工具
npm install -g @vscode/vsce

# 2. 代码质量工具
npm install -g prettier eslint

# 3. Conda 环境配置（详见下方）
```

### Conda 环境配置

创建项目专用的 conda 环境，避免依赖冲突：

```bash
# 1. 创建并激活 conda 环境
conda create -n ai-reiner python=3.11 -y
conda activate ai-reiner

# 2. 创建 environment.yml 用于团队协作
cat > environment.yml << 'EOF'
name: ai-reiner
channels:
  - conda-forge
  - defaults
dependencies:
  - python=3.11
  - pip
  - pip:
    - fastapi>=0.104.0
    - uvicorn[standard]>=0.24.0
    - anthropic>=0.18.0
    - openai>=1.0.0
    - jinja2>=3.1.0
    - pydantic>=2.5.0
    - pydantic-settings>=2.1.0
    - python-dotenv>=1.0.0
    - sqlalchemy>=2.0.0
    - aiofiles>=23.0.0
    - click>=8.1.0
    - typer>=0.9.0
    - pytest>=7.4.0
    - pytest-asyncio>=0.21.0
    - httpx>=0.25.0
    - pyyaml>=6.0.0
EOF

# 3. 从 environment.yml 安装依赖
conda env update -f environment.yml

# 4. 验证安装
python --version  # 应显示 Python 3.11.x
pip list | grep -E "fastapi|anthropic|jinja2"
```

### 环境变量配置

```bash
# 在 conda 环境中配置环境变量
# 方法 1: 创建 activate.d 脚本（推荐，自动激活）
mkdir -p $CONDA_PREFIX/etc/conda/activate.d
cat > $CONDA_PREFIX/etc/conda/activate.d/ai-reiner-env.sh << 'EOF'
#!/bin/bash
export ANTHROPIC_API_KEY="${ANTHROPIC_API_KEY:-your-api-key-here}"
export REFINER_PORT=7654
export REFINER_LOG_LEVEL="DEBUG"
export REFINER_DATA_DIR="$HOME/.refiner"
export REFINER_OUTPUT_DIR="$HOME/AI_Knowledge"
EOF

# 方法 2: 使用 .env 文件
cat > .env.example << 'EOF'
# LLM API Keys
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxx
OPENAI_API_KEY=sk-xxxxxxxxxx
DEEPSEEK_API_KEY=sk-xxxxxxxxxx

# Server Config
REFINER_PORT=7654
REFINER_HOST=127.0.0.1

# Paths
REFINER_DATA_DIR=~/.refiner
REFINER_OUTPUT_DIR=~/AI_Knowledge

# Logging
REFINER_LOG_LEVEL=INFO
EOF

# 复制并填写真实密钥
cp .env.example .env
```

## 1.2 项目初始化

```bash
# 项目根目录结构
AI-Reiner/
├── packages/
│   ├── vscode-extension/    # VS Code 插件
│   ├── refiner-server/      # Python 本地服务
│   └── refiner-cli/         # CLI 工具
├── design/                   # 设计文档
├── docs/                     # 用户文档
└── scripts/                  # 构建脚本
```

---

# 二、分阶段实施

## 阶段一：技术验证 (v0.1, ~2 周)

### 目标
验证核心可行性，打通 LLM 调用和 Markdown 生成流程

### 任务清单

| 任务 | 优先级 | 预计时间 |
|------|--------|----------|
| 1.1 搭建本地服务框架 (FastAPI) | P0 | 2 天 |
| 1.2 实现 LLM 调用模块 (Anthropic SDK) | P0 | 2 天 |
| 1.3 实现基础模板引擎 (Jinja2) | P0 | 1 天 |
| 1.4 设计并实现三种 Prompt 模板 | P0 | 2 天 |
| 1.5 实现 Markdown 文件生成 | P0 | 1 天 |
| 1.6 编写单元测试 | P1 | 2 天 |
| 1.7 本地端到端测试 | P0 | 1 天 |

### 验收标准
- [ ] 可以通过 API 调用 LLM 并获得归纳结果
- [ ] 可以生成符合模板的 Markdown 文件
- [ ] 单元测试覆盖率 > 70%

### 可交付物
- 本地服务基础代码
- 三种预设模板
- 技术验证报告

---

## 阶段二：VS Code 插件 MVP (v0.5, ~2 周)

### 目标
实现基础的 VS Code 集成，用户可以在编辑器中捕获对话

### 任务清单

| 任务 | 优先级 | 预计时间 |
|------|--------|----------|
| 2.1 初始化 VS Code 插件项目 | P0 | 0.5 天 |
| 2.2 实现右键菜单命令 | P0 | 1 天 |
| 2.3 实现选中文本捕获 | P0 | 1 天 |
| 2.4 实现命令面板入口 | P1 | 0.5 天 |
| 2.5 实现自动元数据采集 (workspace/branch) | P0 | 1 天 |
| 2.6 实现与本地服务的 HTTP 通信 | P0 | 1 天 |
| 2.7 实现状态栏进度显示 | P1 | 1 天 |
| 2.8 实现错误处理与重试机制 | P0 | 1 天 |
| 2.9 插件集成测试 | P0 | 1 天 |
| 2.10 编写用户文档 | P1 | 0.5 天 |

### 验收标准
- [ ] 用户可以通过右键菜单捕获文本
- [ ] 自动获取 workspace 和 git 分支信息
- [ ] 成功调用本地服务并生成文档
- [ ] 基础错误处理正常工作

### 可交付物
- VS Code 插件可安装版本
- 插件使用文档

---

## 阶段三：完整 MVP (v1.0, ~2 周)

### 目标
完善功能，达到可发布状态

### 任务清单

| 任务 | 优先级 | 预计时间 |
|------|--------|----------|
| 3.1 实现配置文件管理 (config.yaml) | P0 | 1 天 |
| 3.2 实现环境变量支持 | P1 | 0.5 天 |
| 3.3 实现 CLI 工具基础功能 | P0 | 2 天 |
| 3.4 实现快捷键支持 | P1 | 0.5 天 |
| 3.5 实现 WebSocket 实时进度推送 | P1 | 1 天 |
| 3.6 完善 Mermaid 图自动生成 | P0 | 1 天 |
| 3.7 完善代码块智能识别 | P0 | 1 天 |
| 3.8 实现本地数据持久化 (SQLite) | P0 | 1 天 |
| 3.9 完善错误处理和日志系统 | P0 | 1 天 |
| 3.10 编写完整测试套件 | P0 | 2 天 |
| 3.11 性能优化与压力测试 | P1 | 1 天 |
| 3.12 打包与发布准备 | P0 | 1 天 |

### 验收标准
- [ ] 三种入口全部可用 (VS Code/CLI/配置)
- [ ] 配置系统完整可用
- [ ] 测试覆盖率 > 80%
- [ ] 性能指标达标 (< 5s 响应)

### 可交付物
- VS Code 插件 (发布到 Marketplace)
- Python 服务 (发布到 PyPI)
- CLI 工具 (pip install 可用)
- 完整用户文档

---

## 阶段四：功能增强 (v1.5, ~4 周)

### 目标
模板自定义、多 LLM 支持

### 任务清单

| 任务 | 优先级 | 预计时间 |
|------|--------|----------|
| 4.1 实现模板编辑器 UI | P1 | 2 天 |
| 4.2 实现模板 CRUD API | P0 | 1 天 |
| 4.3 支持 OpenAI 提供商 | P0 | 1 天 |
| 4.4 支持 DeepSeek 提供商 | P1 | 1 天 |
| 4.5 实现提供商切换逻辑 | P0 | 1 天 |
| 4.6 实现去重与关联功能 | P1 | 2 天 |
| 4.7 实现 Git 自动提交 (可选) | P2 | 2 天 |
| 4.8 扩展测试与文档 | P1 | 2 天 |

### 可交付物
- v1.5 版本发布
- 模板自定义文档

---

## 阶段五：企业级功能 (v2.0, ~4 周)

### 目标
知识库检索、Web UI

### 任务清单

| 任务 | 优先级 | 预计时间 |
|------|--------|----------|
| 5.1 集成向量数据库 (ChromaDB) | P0 | 3 天 |
| 5.2 实现文档 Embedding | P0 | 2 天 |
| 5.3 实现语义搜索 API | P0 | 2 天 |
| 5.4 开发 Web UI (React/Vue) | P0 | 5 天 |
| 5.5 实现团队协作功能 | P1 | 3 天 |
| 5.6 实现评论与讨论 | P2 | 2 天 |

### 可交付物
- v2.0 版本发布
- Web 应用
- 企业版文档

---

# 三、详细实施步骤

## 第一周：技术验证核心

### Day 1-2: 本地服务框架
```bash
# 1. 激活 conda 环境
conda activate ai-reiner

# 2. 创建项目结构
mkdir -p packages/refiner-server/{src,templates,tests}
cd packages/refiner-server

# 3. 创建基础文件
touch src/{main.py,config.py,models.py,api.py}
touch templates/{research.md.j2,design.md.j2,issue.md.j2}
touch tests/test_main.py

# 4. 目录结构
refiner-server/
├── src/
│   ├── main.py          # FastAPI 应用入口
│   ├── config.py        # 配置管理
│   ├── models.py        # 数据模型
│   ├── api.py           # API 路由
│   └── services/
│       ├── llm.py       # LLM 调用服务
│       └── template.py  # 模板渲染服务
├── templates/           # Jinja2 模板
├── tests/               # 测试文件
├── environment.yml      # Conda 依赖
└── .env.example         # 环境变量示例
```

### Day 3-4: LLM 集成
```python
# 实现 LLM 调用模块
# - 配置管理
# - Anthropic SDK 集成
# - 错误处理与重试
```

### Day 5-6: 模板系统
```jinja2
# 创建三种预设模板
# - research.md.j2
# - design.md.j2
# - issue.md.j2
```

### Day 7: 端到端测试
```bash
# 测试完整流程
curl -X POST http://localhost:7654/api/v1/refine \
  -H "Content-Type: application/json" \
  -d '{"messages": [...], "type": "research"}'
```

---

## 第二周：VS Code 插件开发

### Day 1-2: 插件初始化
```bash
# 1. 创建插件项目
npm init -y
npm install -D @types/vscode vsce

# 2. 配置 package.json
# - 定义命令 (contributes.commands)
# - 定义菜单 (contributes.menus)
# - 定义快捷键 (contributes.keybindings)
```

### Day 3-4: 核心功能实现
```typescript
// 实现捕获逻辑
async function captureSelectedText() {
  const editor = vscode.window.activeTextEditor;
  const selection = editor.selection;
  const text = editor.document.getText(selection);

  // 获取上下文
  const workspace = vscode.workspace.name;
  const filePath = editor.document.uri.fsPath;

  // 调用本地服务
  await fetch('http://localhost:7654/api/v1/capture', {
    method: 'POST',
    body: JSON.stringify({ text, context: { workspace, filePath } })
  });
}
```

### Day 5-7: 测试与优化

---

# 四、风险与应对

| 风险 | 影响 | 概率 | 应对措施 |
|------|------|------|----------|
| LLM API 限流 | 高 | 中 | 实现重试机制、支持多提供商 |
| VS Code API 变更 | 中 | 低 | 锁定版本、关注官方公告 |
| 跨平台兼容问题 | 中 | 中 | 优先支持主流平台、CI 测试 |
| 归纳质量不稳定 | 高 | 高 | Prompt 优化、用户反馈循环 |

---

# 五、里程碑检查点

| 里程碑 | 时间 | 检查项 |
|--------|------|--------|
| **M1: 技术验证** | Week 2 | LLM 调用成功、Markdown 生成正常 |
| **M2: 插件 MVP** | Week 4 | VS Code 集成可用、端到端打通 |
| **M3: MVP 发布** | Week 6 | 所有核心功能完成、可发布 |
| **M4: 功能增强** | Week 10 | 模板自定义、多 LLM 支持 |
| **M5: 企业版** | Week 14 | 知识库检索、Web UI |

---

# 六、资源需求

### 人力
- **后端开发** 1 人 (Python/LLM)
- **前端开发** 1 人 (TypeScript/VS Code API)
- **测试** 0.5 人 (兼职)
- **文档** 0.5 人 (兼职)

### 预算
| 项目 | 月度成本 |
|------|----------|
| LLM API 费用 | $50-200 |
| 开发工具订阅 | $20 |
| 云服务 (可选) | $30 |

---

# 七、下一步行动

## 立即开始 (本周)
1. [ ] 确认开发环境和 API 密钥
2. [ ] 创建项目仓库和基础结构
3. [ ] 实现第一个 LLM 调用 Demo

## 本月目标
- [ ] 完成 v0.1 技术验证
- [ ] 开始 VS Code 插件开发
- [ ] 建立持续集成流程

---

# 八、Conda 快速参考

## 日常开发命令

```bash
# 激活环境
conda activate ai-reiner

# 退出环境
conda deactivate

# 查看已安装包
conda list

# 添加新依赖
conda install -n ai-reiner <package-name>
# 或
pip install <package-name>

# 导出环境（用于分享）
conda env export > environment.yml

# 从文件重建环境
conda env update -f environment.yml

# 删除环境（如需重建）
conda env remove -n ai-reiner
```

## 项目依赖管理

```bash
# 开发完成后，确保 environment.yml 最新
conda env export --no-builds | grep -v "^prefix: " > environment.yml

# 提交到 Git
git add environment.yml
git commit -m "chore: update conda environment"
```

## VS Code 集成

在项目根目录创建 `.vscode/settings.json`：

```json
{
  "python.defaultInterpreterPath": "/path/to/conda/envs/ai-reiner/bin/python",
  "python.terminal.activateEnvironment": true,
  "python.linting.enabled": true,
  "python.linting.pylintEnabled": true,
  "python.formatting.provider": "black"
}
```

## 故障排查

| 问题 | 解决方案 |
|------|----------|
| 环境未找到 | `conda env list` 检查是否存在 |
| 依赖冲突 | `conda update --all` 更新所有包 |
| 端口被占用 | `export REFINER_PORT=7655` 更换端口 |
| API Key 无效 | 检查 `.env` 文件中的密钥配置 |

---

**文档版本：** v1.1
**制定日期：** 2026-03-22
**更新日期：** 2026-03-22
**负责人：** [待填写]
