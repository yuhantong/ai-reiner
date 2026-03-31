# AI Reiner VS Code 插件测试指南

## ✅ 服务器状态

服务器已在后台运行（Mock 模式）：
- URL: http://127.0.0.1:7654
- Provider: mock
- 状态: ✅ 运行中

---

## 🧪 快速开始

### 步骤 1: 打开 VS Code 插件项目

```bash
cd /home/ubuntu/code/AI-Reiner/packages/vscode-extension
code .
```

### 步骤 2: 启动调试

1. 在 VS Code 中按 `F5`
2. 等待新的 "Extension Development Host" 窗口打开

### 步骤 3: 测试捕获功能

在扩展开发宿主窗口中创建测试文件，输入：

```
User: 如何优化 Python 列表查找性能？
Assistant: 可以使用字典或集合来优化。列表查找是 O(n)，而字典和集合的查找是 O(1)。
建议将频繁查找的列表转换为字典：{value: True for value in list}
```

然后：
- **选中上述文本** → 右键 → "AI Reiner: Capture Selection"
- 或复制到剪贴板 → `Ctrl+Shift+P` → "AI Reiner: Capture from Clipboard"

### 步骤 4: 查看结果

处理完成后点击通知中的 "Open" 按钮查看生成的 Markdown 文件。

文件保存在：`~/AI_Knowledge/`

---

## 🐛 调试技巧

| 操作 | 快捷键 |
|------|--------|
| 打开开发者工具 | `Ctrl+Shift+I` |
| 重新加载窗口 | `Ctrl+R` |
| 停止调试 | `Shift+F5` |
| 打开命令面板 | `Ctrl+Shift+P` |

---

## 📊 预期结果

### Mock 模式生成的 Markdown

```markdown
---
title: "untitled - research"
date: "2026-03-22T23:30:00"
tags: ["research", "untitled"]
project: "untitled"
type: "Research"
---

## 1. 核心摘要
关于 Python 性能优化的问题讨论...

## 2. 关键要点
- 列表查找复杂度为 O(n)
- 字典查找复杂度为 O(1)
- 建议使用字典优化
...
```

---

## ⚠️ 常见问题

### "Cannot connect to server"
```bash
# 检查服务器状态
curl http://localhost:7654/health
```

### "No text selected"
需要先选中要捕获的文本

### 扩展未激活
按 `Ctrl+Shift+P` → "Reload Window"

---

## 📝 测试清单

- [ ] 右键菜单捕获
- [ ] 剪贴板捕获
- [ ] 配置服务器命令
- [ ] Markdown 生成正确
- [ ] 通知显示正常
- [ ] 文件保存位置正确

---

**准备就绪！开始测试吧 🚀**
