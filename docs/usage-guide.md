# AI Reiner 使用指南

完整的使用示例和最佳实践。

---

## 📚 目录

1. [快速开始](#快速开始)
2. [使用场景](#使用场景)
3. [CLI 工具详解](#cli-工具详解)
4. [VS Code 插件](#vs-code-插件)
5. [本地 LLM 配置](#本地-llm-配置)
6. [高级配置](#高级配置)
7. [v1.5 新功能](#v15-新功能)
8. [故障排查](#故障排查)

---

## 快速开始

### 1. 安装（一键）

```bash
bash /home/ubuntu/code/AI-Reiner/scripts/install.sh
```

### 2. 启动服务器

```bash
# 使用本地 LLM
bash /home/ubuntu/code/AI-Reiner/scripts/start-server.sh local

# 或使用 Mock 模式（快速测试）
bash /home/ubuntu/code/AI-Reiner/scripts/start-server.sh mock
```

### 3. 捕获对话

```bash
# 激活环境
conda activate ai-reiner

# 从文件捕获
python -m ai_reiner.cli capture conversation.txt

# 从管道捕获
cat chat.txt | python -m ai_reiner.cli capture -
```

---

## 使用场景

### 场景 1: 研究笔记

**场景**：记录阅读技术文档时的笔记和思考

**输入文件** `research_notes.txt`：
```
User: 我在研究 Redis 的缓存策略，有什么要注意的吗？
Assistant: Redis 有几种缓存策略需要注意：
1. LRU (Least Recently Used) - 默认策略
2. LFU (Least Frequently Used) - 适合访问模式稳定的场景
3. TTL (Time To Live) - 设置过期时间
4. 主动过期 - 定期清理

选择时要考虑：
- 数据访问模式（热点数据 vs 均匀分布）
- 内存容量
- 业务对延迟的要求
```

**命令**：
```bash
python -m ai_reiner.cli capture research_notes.txt --type research --topic "Redis 缓存策略研究"
```

**生成的 Markdown**：
```markdown
---
title: "Redis 缓存策略研究"
date: "2026-03-23T00:10:00"
tags: ["research", "notes"]
project: "notes"
type: "Research"
---

## 1. 核心摘要

本次研究讨论了 Redis 的四种缓存策略及其选择考量...

## 2. 关键要点

- LRU 策略是 Redis 的默认选择，适合大多数场景
- LFU 策略适用于访问模式稳定的场景
- TTL 策略通过设置过期时间自动清理数据
- 主动过期策略提供更精确的控制
...
```

---

### 场景 2: 问题排查

**场景**：记录 Bug 修复过程

**输入** `bug_fix.txt`：
```
User: 登录功能报错 500
Assistant: 请提供以下信息：
1. 完整的错误堆栈
2. 最近修改的代码
3. 复现步骤

User: 错误堆栈：NullPointerException at UserService.login()
Assistant: 这是空指针异常。检查代码：
1. UserService 中是否正确初始化了依赖
2. 数据库连接是否正常
3. 用户输入是否进行了验证

建议修复：
- 添加 null 检查
- 使用 @Autowired 注解确保依赖注入
- 添加单元测试覆盖登录逻辑
```

**命令**：
```bash
python -m ai_reiner.cli capture bug_fix.txt --type issue --topic "登录功能 500 错误修复"
```

---

### 场景 3: 架构设计

**场景**：记录系统架构讨论

**输入** `architecture.txt`：
```
User: 我们要设计一个微服务架构
Assistant: 建议考虑以下组件：
1. API Gateway - 统一入口，负责路由和认证
2. 服务发现 - 使用 Consul 或 Eureka
3. 配置中心 - Spring Cloud Config
4. 消息队列 - RabbitMQ 或 Kafka
5. 监控和追踪 - Prometheus + Grafana + Jaeger

服务间通信：
- 同步通信：gRPC (高性能)
- 异步通信：消息队列 (解耦)

数据存储：
- 主数据库：PostgreSQL
- 缓存层：Redis
- 搜索引擎：Elasticsearch
```

**命令**：
```bash
python -m ai_reiner.cli capture architecture.txt --type design
```

---

### 场景 4: 从剪贴板快速捕获

**场景**：在浏览器或文档中看到有价值的对话

**命令**：
```bash
# macOS
pbpaste | python -m ai_reiner.cli capture - --type research

# Linux/Wsl
xclip -selection clipboard -o | python -m ai_reiner.cli capture -

# 或先粘贴到文件
cat > quick.txt
[粘贴对话]
^D
python -m ai_reiner.cli capture quick.txt
```

---

### 场景 5: Git 日志捕获

**场景**：将 Git 提交历史转化为文档

**命令**：
```bash
# 捕获最近 10 条提交
git log -10 --pretty=format:"User: %an%n%n%b" | \
  python -m ai_reiner.cli capture - --type research --topic "Git 提交历史"
```

---

## CLI 工具详解

### capture 命令

**语法**：
```bash
python -m ai_reiner.cli capture [OPTIONS] [INPUT]
```

**参数**：
- `INPUT`：文件路径，`-` 表示标准输入，省略则进入交互模式

**选项**：
- `--type, -t`：文档类型 (research/design/issue)
- `--topic`：自定义主题/标题
- `--output, -o`：输出目录
- `--no-open`：不自动打开生成的文件
- `--format`：输出格式 (markdown/json) - *预留*

**示例**：
```bash
# 基本用法
python -m ai_reiner.cli capture chat.txt

# 指定类型
python -m ai_reiner.cli capture chat.txt --type issue

# 自定义主题
python -m ai_reiner.cli capture chat.txt --topic "性能优化讨论"

# 管道输入
cat chat.txt | python -m ai_reiner.cli capture -

# 指定输出目录
python -m ai_reiner.cli capture chat.txt --output ~/Documents/Notes

# 不自动打开文件
python -m ai_reiner.cli capture chat.txt --no-open
```

---

### refine 命令

**语法**：
```bash
python -m ai_reiner.cli refine CAPTURE_ID [OPTIONS]
```

**用途**：对已捕获的对话重新归纳（例如使用不同的模板）

**示例**：
```bash
# 基本用法
python -m ai_reiner.cli refine abc-123-def

# 使用自定义模板
python -m ai_reiner.cli refine abc-123-def --template custom
```

---

### status 命令

**语法**：
```bash
python -m ai_reiner.cli status
```

**显示**：
- 服务器状态（在线/离线）
- 服务器版本
- LLM Provider 信息
- 输出目录

**示例**：
```bash
$ python -m ai_reiner.cli status

✓ Server Status: Online
   Version: 0.1.0
   URL: http://localhost:7654

Server Configuration:
   Provider: local
   Model: claude-sonnet-4-6
   Output: /home/ubuntu/AI_Knowledge
```

---

### config 命令

#### config list - 列出所有配置

```bash
python -m ai_reiner.cli config list
```

#### config get - 查看配置项

```bash
python -m ai_reiner.cli config get server_url
python -m ai_reiner.cli config get default_type
```

#### config set - 设置配置

```bash
# 会话级别（仅本次有效）
python -m ai_reiner.cli config set server_url http://localhost:8080

# 永久保存
python -m ai_reiner.cli config set server_url http://localhost:8080 --global
```

#### config edit - 编辑配置文件

```bash
python -m ai_reiner.cli config edit
```

**配置文件格式** (`~/.refiner/config.yaml`):
```yaml
server:
  url: "http://localhost:7654"
  timeout: 120

defaults:
  type: "research"
  output_dir: "~/AI_Knowledge"
  auto_open: false

capture:
  auto_detect_type: true
  include_metadata: true

display:
  show_progress: true
  color_output: true
```

---

## VS Code 插件

### 安装插件

1. 在 VS Code 中打开插件项目：
```bash
cd /home/ubuntu/code/AI-Reiner/packages/vscode-extension
code .
```

2. 按 `F5` 启动调试

### 使用插件

#### 右键菜单捕获

1. 在编辑器中选中对话文本
2. 右键 → "AI Reiner: Capture Selection"
3. 等待处理完成
4. 点击通知中的 "Open" 查看结果

#### 命令面板捕获

1. 复制对话到剪贴板
2. `Ctrl+Shift+P` 打开命令面板
3. 输入 "AI Reiner: Capture from Clipboard"
4. 查看生成的文档

#### 配置服务器

1. `Ctrl+Shift+P` 打开命令面板
2. 输入 "AI Reiner: Configure Server"
3. 输入服务器地址

### 插件设置

在 VS Code 设置中搜索 `aiReiner`：

```json
{
  "aiReiner.serverUrl": "http://localhost:7654",
  "aiReiner.autoDetectDocumentType": true,
  "aiReiner.defaultDocumentType": "research"
}
```

---

## 本地 LLM 配置

### 模型下载

已下载的模型：
```
~/.refiner/models/Qwen/Qwen2.5-3B-Instruct-GGUF/
├── qwen2.5-3b-instruct-q2_k.gguf      (1.3GB) - 最快
├── qwen2.5-3b-instruct-q4_k_m.gguf    (2.0GB) - 推荐 ⭐
├── qwen2.5-3b-instruct-q5_k_m.gguf    (2.3GB) - 更高质量
└── qwen2.5-3b-instruct-q6_k.gguf      (2.7GB) - 高质量
```

### 启动本地 LLM

```bash
# 方法 1：使用启动脚本（推荐）
bash /home/ubuntu/code/AI-Reiner/scripts/start-server.sh local

# 方法 2：手动启动
conda activate ai-reiner
cd /home/ubuntu/code/AI-Reiner/packages/refiner-server/src
export REFINER_LLM_PROVIDER=local
export REFINER_LOCAL_MODEL_PATH=~/.refiner/models/Qwen/Qwen2.5-3B-Instruct-GGUF/qwen2.5-3b-instruct-q4_k_m.gguf
python main.py
```

### 性能对比

| 模型 | 大小 | 响应时间 | 质量 | 推荐用途 |
|------|------|----------|------|----------|
| Mock | - | < 1秒 | 模拟数据 | 开发测试 |
| q2_k | 1.3GB | ~30秒 | 基础 | 快速验证 |
| q4_k_m | 2.0GB | ~50秒 | 良好 | 日常使用 ⭐ |
| q5_k_m | 2.3GB | ~70秒 | 很好 | 重要文档 |
| q6_k | 2.7GB | ~90秒 | 优秀 | 正式文档 |

---

## 高级配置

### 环境变量

```bash
# 服务器配置
export REFINER_SERVER_URL="http://localhost:7654"
export REFINER_TIMEOUT="120"

# LLM 配置
export REFINER_LLM_PROVIDER="local"
export REFINER_LOCAL_MODEL_PATH="~/.refiner/models/.../q4_k_m.gguf"

# 默认值
export REFINER_DEFAULT_TYPE="research"
export REFINER_OUTPUT_DIR="~/AI_Knowledge"
export REFINER_AUTO_OPEN="false"
```

### 使用云端 API

**Anthropic Claude**：
```bash
export ANTHROPIC_API_KEY="sk-ant-xxxxx"
bash /home/ubuntu/code/AI-Reiner/scripts/start-server.sh anthropic
```

**OpenAI GPT**：
```bash
export OPENAI_API_KEY="sk-xxxxx"
bash /home/ubuntu/code/AI-Reiner/scripts/start-server.sh openai
```

### 自定义模板

1. 创建模板目录：
```bash
mkdir -p ~/.refiner/templates
```

2. 创建模板文件 `custom.md.j2`：
```jinja2
---
title: "{{ title }}"
date: "{{ date }}"
tags: {{ tags | tojson }}
---

## 摘要

{{ summary }}

## 要点

{% for point in key_points %}
- {{ point }}
{% endfor %}

## 详细内容

{{ detailed_content }}
```

3. 使用自定义模板：
```bash
python -m ai_reiner.cli refine CAPTURE_ID --template custom
```

---

## 故障排查

### 问题 1: 服务器无法启动

**症状**：
```
OSError: [Errno 48] Address already in use
```

**解决**：
```bash
# 查找占用端口的进程
lsof -i :7654

# 停止进程
kill -9 <PID>

# 或更换端口
export REFINER_PORT=7655
python main.py
```

---

### 问题 2: 本地 LLM 加载失败

**症状**：
```
FileNotFoundError: Local model not found
```

**解决**：
```bash
# 检查模型文件
ls -lh ~/.refiner/models/Qwen/Qwen2.5-3B-Instruct-GGUF/q4_k_m.gguf

# 检查环境变量
echo $REFINER_LOCAL_MODEL_PATH

# 重新设置
export REFINER_LOCAL_MODEL_PATH=/正确路径/qwen2.5-3b-instruct-q4_k_m.gguf
```

---

### 问题 3: CLI 命令找不到

**症状**：
```
command not found: ai-reiner
```

**解决**：
```bash
# 使用 Python 模块方式
python -m ai_reiner.cli status

# 或创建别名
alias reiner="python -m ai_reiner.cli"
echo 'alias reiner="python -m ai_reiner.cli"' >> ~/.bashrc
source ~/.bashrc
```

---

### 问题 4: 输出内容质量不佳

**症状**：英文混杂、格式混乱

**解决**：
```bash
# 1. 确认使用的是更新后的 Prompt
# 2. 如果问题仍存在，尝试更大的模型
export REFINER_LOCAL_MODEL_PATH=.../q5_k_m.gguf  # 更高质量
bash /home/ubuntu/code/AI-Reiner/scripts/start-server.sh local

# 3. 或使用云端 API
export ANTHROPIC_API_KEY=sk-xxx
bash /home/ubuntu/code/AI-Reiner/scripts/start-server.sh anthropic
```

---

### 问题 5: VS Code 插件无法连接服务器

**症状**：
```
Cannot connect to server
```

**解决**：
```bash
# 1. 检查服务器状态
python -m ai_reiner.cli status

# 2. 启动服务器
bash /home/ubuntu/code/AI-Reiner/scripts/start-server.sh mock

# 3. 在 VS Code 中配置服务器地址
# Ctrl+Shift+P → "AI Reiner: Configure Server"
# 输入: http://localhost:7654
```

---

## 最佳实践

### 1. 定期清理

```bash
# 清理旧文档（保留最近 30 天）
find ~/AI_Knowledge -name "*.md" -mtime +30 -delete

# 清理服务器缓存
rm -rf ~/.refiner/captures/*
```

### 2. 批量处理

```bash
# 处理目录中的所有对话文件
for file in ~/conversations/*.txt; do
    python -m ai_reiner.cli capture "$file" --type research
done
```

### 3. Git 集成

```bash
# 创建 Git 别名
git config --global alias.refine '!f() { echo "$@" | python -m ai_reiner.cli capture - --type research; }; f'

# 使用
git refactor "这是我的提交信息"
```

### 4. 定期备份

```bash
# 备份生成的文档
rsync -av ~/AI_Knowledge/ ~/backup/AI_Knowledge-$(date +%Y%m%d)/
```

---

## v1.5 新功能

### 多 LLM 提供商支持

AI Reiner v1.5 支持多种 LLM 提供商，并可以在运行时动态切换。

#### 支持的提供商

| 提供商 | 说明 | 需要配置 |
|--------|------|----------|
| `mock` | 测试模式，返回模拟数据 | 无 |
| `local` | 本地模型 (Qwen2.5-3B) | 需下载模型 |
| `anthropic` | Anthropic Claude | `ANTHROPIC_API_KEY` |
| `openai` | OpenAI GPT | `OPENAI_API_KEY` |
| `deepseek` | DeepSeek | `DEEPSEEK_API_KEY` |

#### 运行时切换

无需重启服务器即可切换 LLM 提供商：

```bash
# 切换到 DeepSeek
curl -X POST http://localhost:7654/api/v1/provider/switch \
  -H "Content-Type: application/json" \
  -d '{"provider": "deepseek"}'

# 响应
{
  "status": "success",
  "old_provider": "local",
  "new_provider": "deepseek"
}
```

#### 查看提供商信息

```bash
curl http://localhost:7654/api/v1/provider

# 响应
{
  "provider": "deepseek",
  "model": "deepseek-chat",
  "supports_streaming": true
}
```

### 模板管理

AI Reiner v1.5 支持自定义模板，可以根据需求创建个性化输出格式。

#### 内置模板

- **Research**: 研究笔记模板，包含摘要、关键要点、数据对比
- **Design**: 设计文档模板，包含架构要点、架构图、接口定义
- **Issue**: 问题排查模板，包含问题分析、解决方案、避坑指南

#### 自定义模板

**通过 API 创建模板**：

```bash
# 创建自定义模板
cat > my_template.md.j2 << 'EOF'
---
title: "{{ title }}"
date: "{{ date }}"
tags: {{ tags | tojson }}
---

# {{ title }}

{{ summary }}

{% if key_points %}
## 要点
{% for point in key_points %}
- {{ point }}
{% endfor %}
{% endif %}
EOF

# 上传到服务器
curl -X PUT http://localhost:7654/api/v1/templates/my-custom \
  -H "Content-Type: application/json" \
  -d '{"content": "'"$(cat my_template.md.j2)"'", "description": "我的自定义模板"}'
```

**通过 VS Code 编辑模板**：

1. 打开命令面板 (Ctrl+Shift+P)
2. 选择 `AI Reiner: New Template`
3. 输入模板名称和描述
4. 编辑模板内容
5. 点击状态栏的 "Save as New Template" 按钮

**列出所有模板**：

```bash
curl http://localhost:7654/api/v1/templates
```

### 去重与关联

AI Reiner v1.5 支持检测相似文档和建立文档关联。

#### 查找相似文档

```bash
# 查找与某捕获相似的文档
curl "http://localhost:7654/api/v1/captures/{id}/similar?threshold=0.7&limit=10"

# 响应
{
  "capture_id": "xxx",
  "similar_captures": [
    {
      "id": "yyy",
      "topic": "相似主题",
      "similarity": 0.85
    }
  ]
}
```

#### 创建文档关联

```bash
# 创建关联
curl -X POST "http://localhost:7654/api/v1/captures/{id}/associate" \
  -H "Content-Type: application/json" \
  -d '{"related_id": "yyy", "association_type": "similar"}'
```

### WebSocket 实时进度

AI Reiner v1.5 支持 WebSocket 实时进度更新，可以实时查看文档处理进度。

#### 连接 WebSocket

```javascript
// JavaScript 客户端示例
const ws = new WebSocket('ws://localhost:7654/ws');

ws.onopen = () => {
  // 订阅特定捕获的更新
  ws.send(JSON.stringify({
    action: 'subscribe',
    capture_id: 'xxx'
  }));
};

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);

  if (data.event === 'progress') {
    console.log(`进度: ${data.progress}% - ${data.message}`);
  }

  if (data.event === 'error') {
    console.error(`错误: ${data.message}`);
  }
};
```

#### 进度事件格式

```json
// 开始事件
{
  "event": "progress",
  "stage": "started",
  "progress": 0,
  "message": "Processing started"
}

// 进度更新
{
  "event": "progress",
  "stage": "processing",
  "progress": 50,
  "message": "Processing with LLM"
}

// 完成事件
{
  "event": "progress",
  "stage": "completed",
  "progress": 100,
  "data": {
    "document_id": "xxx",
    "markdown_path": "/path/to/doc.md"
  }
}

// 错误事件
{
  "event": "error",
  "message": "Error details"
}
```

---

## 常见问题 (FAQ)

**Q: 支持哪些 LLM？**

A: 支持 Mock（测试）、本地（Qwen2.5-3B）、Anthropic Claude、OpenAI GPT、DeepSeek。

**Q: 响应时间多长？**

A: Mock < 1秒，本地 LLM 30-90秒（取决于模型大小），云端 API 5-15秒。

**Q: 能离线使用吗？**

A: 使用本地 LLM 模式可以完全离线使用。

**Q: 数据安全吗？**

A: 所有处理都在本地进行，使用云端 API 时才会发送对话内容。

**Q: 能处理多长的对话？**

A: 默认最大 4096 tokens，约相当于 2-3 页文本。可通过配置调整。

**Q: 如何切换 LLM 提供商？**

A: 使用 API 切换：`POST /api/v1/provider/switch`，或设置环境变量后重启服务器。

**Q: 可以自定义输出模板吗？**

A: 可以，通过 VS Code 插件或 API 创建自定义模板。

**Q: 如何实时查看处理进度？**

A: 连接 WebSocket `ws://localhost:7654/ws` 订阅进度更新。

---

## 获取帮助

- 查看 README: `cat /home/ubuntu/code/AI-Reiner/README.md`
- 查看进度: `cat /home/ubuntu/code/AI-Reiner/PROGRESS.md`
- 运行测试: `bash /home/ubuntu/code/AI-Reiner/scripts/test-api-flow.sh`

---

**文档版本：** v1.5
**最后更新：** 2026-03-31
