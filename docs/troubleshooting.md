# AI Reiner 故障排查快速参考

## 常见问题速解

| 问题 | 快速解决 |
|------|----------|
| 端口被占用 | `lsof -i :7654 \| kill -9 <PID>` |
| CLI 命令找不到 | `python -m ai_reiner.cli <command>` |
| 服务器不响应 | `python -m ai_reiner.cli status` |
| 模型加载失败 | 检查 `REFINER_LOCAL_MODEL_PATH` |
| VS Code 插件无法连接 | 启动服务器：`bash scripts/start-server.sh mock` |

## 紧急恢复命令

```bash
# 1. 重置一切
pkill -f "main.py"
conda activate ai-reiner
python -m ai_reiner.cli status

# 2. 使用 Mock 模式快速测试
bash /home/ubuntu/code/AI-Reiner/scripts/start-server.sh mock

# 3. 测试连接
curl http://localhost:7654/health
```

## 调试模式

```bash
# 启用调试日志
export REFINER_LOG_LEVEL=DEBUG
python main.py

# CLI 调试
python -m ai_reiner.cli --debug capture test.txt
```

## 日志位置

- 服务器日志: `~/.refiner/logs/refiner.log`
- 配置文件: `~/.refiner/config.yaml`
- 输出目录: `~/AI_Knowledge/`
- 模型目录: `~/.refiner/models/`

## 快速重装

```bash
# 一键重装
bash /home/ubuntu/code/AI-Reiner/scripts/install.sh
```

## 获取帮助

```bash
# CLI 帮助
python -m ai_reiner.cli --help

# 命令帮助
python -m ai_reiner.cli capture --help

# 查看文档
cat /home/ubuntu/code/AI-Reiner/docs/usage-guide.md
```
