# IAS GUI - 对话式界面

> Industrial AI Agent Studio - 对话式需求输入

## ✨ 最新功能

IAS GUI 现已支持**对话式交互**！像与 AI 助手聊天一样开发软件。

```
你: 开发一个五子棋游戏
IAS: ✅ 开始生成...

你: 把棋盘改成 19x19
IAS: ✅ 重新生成...

你: 添加悔棋功能
IAS: ✅ 已添加
```

---

## 🚀 快速开始

### 启动 GUI

```bash
# 方法 1: 命令行
set STEPFUN_API_KEY=uyrtfBJIXgt9b939XH8JIyaDze4V47dJRFoPPT0yDBwsRW5vLaX64M9hgpJhdXLs
.venv\Scripts\python.exe -m ias gui

# 方法 2: 启动脚本
start_gui_chat.bat
```

### 开始对话

1. 在底部输入框输入需求
2. 按 **Ctrl+Enter** 或点击"发送"
3. 点击"生成项目"或按 **F5**
4. 查看 IAS 的回复

### 迭代修改

继续输入修改意见，点击"生成项目"即可。

---

## 📖 界面说明

```
┌──────────────────────────────────────────────────────┐
│ 对话历史显示区                                         │
│  你: 需求...                    [右侧]                │
│  IAS: ✅ 生成完成...             [左侧]                │
└──────────────────────────────────────────────────────┘
┌──────────────────────────────────────────────────────┐
│ 输入: 添加功能                    [发送] [清空对话]   │
└──────────────────────────────────────────────────────┘
```

---

## 🎯 核心特性

- ✅ **对话式输入** - 自然的人机交互
- ✅ **历史记录** - 完整保留对话
- ✅ **迭代开发** - 逐步完善项目
- ✅ **状态反馈** - 实时生成进度
- ✅ **错误处理** - 清晰的错误提示

---

## 💡 使用技巧

### 1. 清晰描述
```
开发一个五子棋游戏，15x15 棋盘，双人对战
```

### 2. 逐步完善
```
第1轮: 开发计算器（基础功能）
第2轮: 添加科学计算
第3轮: 添加单位转换
```

### 3. 问题反馈
```
修复: 除法运算符错误
添加: 键盘快捷键支持
优化: 使用深色主题
```

---

## 📚 完整文档

| 文档 | 描述 |
|------|------|
| `CHAT_GUIDE.md` | 完整使用指南 |
| `CHAT_FEATURE.md` | 功能详细说明 |
| `CHAT_README.md` | 快速参考 |
| `CHAT_COMPLETE.md` | 完成报告 |

---

## 🎨 示例对话

### 示例 1: 游戏开发

```
你: 开发一个贪吃蛇游戏

IAS: 🚀 开始生成项目...
    需求：开发一个贪吃蛇游戏
    工作区：workspace/snake_game
    模式：在线模式（StepFun）

IAS: ✅ 项目生成完成！
    已生成 4 个文件：
      • main.py
      • requirements.txt
      • README.md
      • config/app.yaml

你: 添加障碍物功能

IAS: 🚀 开始生成项目...
    需求：添加障碍物功能
    ...
```

### 示例 2: 工具开发

```
你: 开发一个 Markdown 编辑器

IAS: ✅ 生成完成

你: 添加实时预览功能

IAS: ✅ 重新生成...

你: 添加导出 PDF 功能

IAS: ✅ 已添加
```

---

## 🔧 技术实现

### 新增组件

**ChatPanel** (`src/ias/interface/gui_chat.py`)
```python
class ChatPanel(QWidget):
    message_sent = Signal(str)
    
    def add_user_message(content: str)
    def add_system_message(content: str)
    def get_last_user_message() -> str | None
    def clear_conversation()
```

### 主窗口集成

**MainWindow** (`src/ias/interface/gui.py`)
```python
# 使用对话面板
self.chat_panel = ChatPanel()
self.chat_panel.message_sent.connect(self._on_chat_message)

# 获取用户输入
requirement = self.chat_panel.get_last_user_message()

# 添加系统回复
self.chat_panel.add_system_message("✅ 生成完成！")
```

---

## 📊 对比

| 特性 | 旧版本 | 新版本 |
|------|--------|--------|
| 输入方式 | 文本框 | 对话面板 |
| 历史记录 | ❌ | ✅ |
| 迭代修改 | ⚠️ | ✅ |
| 上下文 | ❌ | ✅ |
| 调试 | ❌ | ✅ |

---

## ✅ 测试结果

```bash
# 语法检查
✅ PASS

# 单元测试
✅ ChatPanel 组件
✅ 消息发送
✅ 历史管理
✅ 工作流

# 集成测试
✅ GUI 启动
✅ 对话交互
✅ 生成流程
```

---

## 🎉 开始使用

```bash
# 启动对话式 GUI
set STEPFUN_API_KEY=uyrtfBJIXgt9b939XH8JIyaDze4V47dJRFoPPT0yDBwsRW5vLaX64M9hgpJhdXLs
.venv\Scripts\python.exe -m ias gui
```

**像聊天一样开发软件！** 🚀

---

详细说明请查看：
- `CHAT_GUIDE.md` - 使用指南
- `CHAT_FEATURE.md` - 功能对比
