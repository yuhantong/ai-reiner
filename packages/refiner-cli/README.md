# AI Reiner CLI

命令行工具，用于捕获 AI 对话并将其归纳为结构化的 Markdown 文档。

## 安装

```bash
# 从源码安装
pip install -e .

# 或使用 pip（发布后）
pip install ai-reiner
```

## 快速开始

### 捕获对话

从文件捕获：
```bash
reiner capture conversation.txt
```

从管道捕获：
```bash
cat conversation.txt | reiner capture -
```

交互式输入：
```bash
reiner capture
```

### 指定类型

```bash
reiner capture conversation.txt --type issue
reiner capture conversation.txt --type design
reiner capture conversation.txt --type research
```

### 配置服务器

```bash
# 查看配置
reiner config

# 设置服务器地址
reiner config set server_url http://localhost:7654

# 设置默认文档类型
reiner config set default_type research
```

### 查看状态

```bash
reiner status
```

## 命令

### capture
捕获对话并归纳为 Markdown

```bash
reiner capture [OPTIONS] [INPUT]
```

**参数：**
- `INPUT`: 输入文件路径，或 `-` 表示标准输入

**选项：**
- `--type`: 文档类型 (research/design/issue)
- `--topic`: 自定义主题
- `--output`: 输出目录
- `--no-open`: 不自动打开生成的文件
- `--format`: 输出格式 (markdown/json)

### refine
归纳已捕获的对话

```bash
reiner refine [OPTIONS] CAPTURE_ID
```

**选项：**
- `--template`: 自定义模板
- `--output`: 输出目录

### config
管理配置

```bash
reiner config [COMMAND] [ARGS]...
```

**子命令：**
- `get`: 查看配置项
- `set`: 设置配置项
- `list`: 列出所有配置
- `edit`: 编辑配置文件

### status
查看服务器状态

```bash
reiner status
```

### init
初始化配置文件

```bash
reiner init
```

## 配置

配置文件位置：`~/.reiner/config.yaml`

```yaml
server:
  url: "http://localhost:7654"
  timeout: 120

defaults:
  type: "research"
  output_dir: "~/AI_Knowledge"
  auto_open: true

capture:
  auto_detect_type: true
  include_metadata: true
```

## 环境变量

```bash
export REFINER_SERVER_URL="http://localhost:7654"
export REFINER_DEFAULT_TYPE="research"
export REFINER_OUTPUT_DIR="~/AI_Knowledge"
export REFINER_AUTO_OPEN="true"
```

## 示例

### 研究笔记

```bash
reiner capture research_notes.txt --type research
```

### 问题排查

```bash
reiner capture bug_report.txt --type issue --topic "登录失败"
```

### 设计文档

```bash
reiner capture design_discussion.txt --type design
```

### 管道输入

```bash
# 从剪贴板捕获
pbpaste | reiner capture - --type issue

# 从其他命令输出
git log -10 | reiner capture - --type research --topic "Git 历史"
```

## 开发

```bash
# 安装开发依赖
pip install -e ".[dev]"

# 运行测试
pytest

# 代码格式化
black src/

# 类型检查
mypy src/
```

## 许可证

ISC
