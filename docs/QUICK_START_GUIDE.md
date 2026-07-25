# 🚀 IAS v2.0.0 快速入门教程

**预计阅读时间**: 5 分钟
**目标读者**: 新用户
**版本**: IAS v2.0.0

---

## 📋 目录

1. [安装和配置](#安装和配置)
2. [第一次启动](#第一次启动)
3. [创建你的第一个项目](#创建你的第一个项目)
4. [迭代修改](#迭代修改)
5. [查看和导出代码](#查看和导出代码)
6. [常见问题](#常见问题)

---

## 安装和配置

### 1.1 环境要求

确保你的系统满足以下要求：

| 要求 | 推荐版本 |
|------|---------|
| Python | 3.10 - 3.13 (推荐 3.12) |
| 操作系统 | Windows 10/11 |
| 内存 | 4GB+ |
| 网络 | 需要连接 StepFun API |

### 1.2 克隆仓库

```bash
git clone https://github.com/xiaowulai-s/AI_Agent.git
cd AI_Agent
```

### 1.3 创建虚拟环境

```bash
# 使用 Python 3.12
python -3.12 -m venv .venv

# 激活虚拟环境
.venv\Scripts\activate  # Windows
# 或
source .venv/bin/activate  # Linux/macOS
```

### 1.4 安装依赖

```bash
pip install -e ".[dev,gui]"
```

这将安装：
- ✅ IAS 核心包
- ✅ 开发工具（pytest, ruff, black）
- ✅ GUI 依赖（PySide6）

### 1.5 配置 API Key

IAS 需要 LLM Provider 的 API Key 才能工作。

**方法 1：环境变量**（推荐）

```bash
# Windows (PowerShell)
$env:STEPFUN_API_KEY = "your_api_key_here"

# Windows (CMD)
set STEPFUN_API_KEY=your_api_key_here

# Linux/macOS
export STEPFUN_API_KEY="your_api_key_here"
```

**方法 2：配置文件**

编辑 `config/provider.yaml`：

```yaml
default: stepfun
providers:
  stepfun:
    api_key: your_api_key_here  # 直接填写（不推荐）
    api_key_env: STEPFUN_API_KEY  # 从环境变量读取（推荐）
```

**获取 StepFun API Key**:
1. 访问 [StepFun 开放平台](https://platform.stepfun.com/)
2. 注册并创建 API Key
3. 复制 Key 并配置到环境变量

---

## 第一次启动

### 2.1 启动 GUI

有几种方式启动 IAS GUI：

**方式 1：使用启动脚本**（推荐）

```bash
# 双击运行
start_gui_chat.bat
```

**方式 2：命令行**

```bash
source .venv/Scripts/activate  # 激活虚拟环境
python run_gui_stepfun.py
```

**方式 3：Python 模块**

```bash
python -m ias gui
```

### 2.2 GUI 界面概览

启动后，你将看到 IAS 的主窗口：

```
┌─────────────────────────────────────────────────────────────────┐
│ Industrial AI Agent Studio                        [_][□][X]      │
├─────────────────────────────────────────────────────────────────┤
│ 💬 对话输入: [开发一个计算器                         ] [发送] [F5] │
├──────────────────────────┬──────────────────────────────────────┤
│ 📁 文件树                 │ 👁️ 代码查看器                         │
│ - main.py                │                                     │
│ - config.yaml            │                                     │
│ - README.md              │                                     │
├──────────────────────────┴──────────────────────────────────────┤
│ 📊 日志面板                                                  │
│ 🧠 阶段 1/3: 需求分析...                                      │
└─────────────────────────────────────────────────────────────────┘
```

**界面说明**：

| 区域 | 功能 |
|------|------|
| **顶部输入栏** | 输入你的软件需求，按 Ctrl+Enter 或点击发送 |
| **文件树（左）** | 显示生成的文件结构，点击查看代码 |
| **代码查看器（右）** | 显示选中文件的源代码 |
| **日志面板（底部）** | 显示 AI 思考过程和生成进度 |

---

## 创建你的第一个项目

### 3.1 输入需求

在顶部的输入框中输入你的软件需求，例如：

```
开发一个计算器
```

或更详细的需求：

```
开发一个支持加减乘除的计算器，
要求：
- 有图形界面
- 支持键盘输入
- 有清除按钮
- 显示计算历史
```

**💡 提示**：
- 需求越详细，生成的代码越符合预期
- IAS 支持自然语言描述
- 可以包含功能列表、技术栈要求等

### 3.2 发送需求

按 **Ctrl+Enter** 或点击 **发送** 按钮。

IAS 会立即开始处理你的需求，你会在日志面板看到实时进度：

```
🧠 阶段 1/3: 需求分析
   📋 需求长度: 45 字符
   ✓ 需求分析完成

🏗️ 阶段 2/3: 架构设计 + 代码生成
   🤖 LLM 思考中...
   📊 代码大小: 16,294 字符

💾 阶段 3/3: 文件写入 + 项目完成
   ✓ main.py
   ✓ requirements.txt
   ✓ README.md
   ✓ config/app.yaml
```

### 3.3 生成项目

需求发送后，点击顶部的 **生成项目** 按钮或按 **F5**。

IAS 会：
1. ✅ 分析你的需求
2. ✅ 设计项目架构
3. ✅ 生成完整代码
4. ✅ 保存到 `workspace/` 目录
5. ✅ 更新文件树

### 3.4 查看生成的代码

在左侧文件树中，你可以看到生成的文件列表：

```
📁 workspace/
   📁 calculator/
      📄 main.py (8,000 字符)
      📄 requirements.txt
      📄 README.md
      📄 config.yaml
```

点击任意文件，右侧代码查看器会显示完整代码。

---

## 迭代修改

### 4.1 基于现有项目修改

IAS 最强大的功能之一是**迭代修改**。你可以持续对话来改进项目。

**示例对话**：

```
你: 开发一个计算器
IAS: ✅ 项目生成完成！（8,000+ 字符）

你: 添加科学计算功能（sin、cos、tan）
IAS: ✓ 检测到现有项目
   ✓ 读取现有代码（8,000+ 字符）
   ✓ 理解修改意图
IAS: ✅ 项目已更新！已添加科学计算功能（10,000+ 字符）

你: 添加计算历史记录
IAS: ✅ 项目已更新！已添加历史记录（12,000+ 字符）

你: 美化界面，添加动画
IAS: ✅ 项目已更新！界面已美化（13,500+ 字符）
```

### 4.2 迭代修改的原理

IAS 的迭代修改流程：

```
1. 检测现有项目
   ↓
2. 读取所有代码文件（16,000+ 字符）
   ↓
3. 在 Prompt 中附加现有代码
   ↓
4. LLM 理解修改意图
   ↓
5. 保留现有功能 + 添加新功能
   ↓
6. 生成更新后的完整代码
```

### 4.3 修改技巧

**✅ 好的修改请求**：
- "添加用户登录功能"
- "将按钮颜色改为蓝色"
- "增加错误处理"
- "添加导出为 Excel 的功能"

**❌ 避免的请求**：
- "重写整个项目"（使用新对话更好）
- "删除所有功能，只保留 X"（考虑重新开始）
- "修复第 42 行的 bug"（太具体，不如描述问题）

---

## 查看和导出代码

### 5.1 运行生成的代码

生成的项目在 `workspace/` 目录下。你可以直接运行：

```bash
cd workspace/calculator
pip install -r requirements.txt
python main.py
```

### 5.2 导出对话历史

IAS 支持将对话历史导出为多种格式：

**通过 GUI**：
1. 右键点击对话
2. 选择 "导出对话"
3. 选择格式（Markdown/JSON/纯文本）

**通过代码**：

```python
from ias.interface.conversation_exporter import ConversationExporter

exporter = ConversationExporter()
exporter.set_history(conversation_history)

# 导出为 Markdown
exporter.export("conversation.md", format="markdown")

# 导出为 JSON
exporter.export("conversation.json", format="json")

# 导出为纯文本
exporter.export("conversation.txt", format="text")
```

---

## 常见问题

### Q1: 如何更改 API Provider？

编辑 `config/provider.yaml`：

```yaml
default: stepfun  # 改为 qwen / openai / ollama / deepseek

providers:
  qwen:
    api_key_env: DASHSCOPE_API_KEY
    base_url: https://dashscope.aliyuncs.com/compatible-mode/v1
    model: qwen-plus
```

然后在 GUI 的设置对话框中选择新的 Provider。

### Q2: 生成失败怎么办？

**检查清单**：

1. ✅ API Key 是否配置正确？
   ```bash
   echo $STEPFUN_API_KEY  # Linux/macOS
   echo %STEPFUN_API_KEY%  # Windows
   ```

2. ✅ 网络连接是否正常？
   ```bash
   ping api.stepfun.com
   ```

3. ✅ 虚拟环境是否激活？
   ```bash
   which python  # 应该指向 .venv/bin/python
   ```

4. ✅ 查看日志面板的错误信息

5. ✅ 尝试重启 GUI

### Q3: 如何提高生成质量？

1. **详细描述需求**
   ```
   ✅ 好: "开发一个支持 Modbus TCP 的 SF6 在线监测软件，包括实时数据显示、历史曲线、报警管理"
   ❌ 差: "开发一个监测软件"
   ```

2. **提供上下文**
   ```
   "基于上一个计算器项目，添加科学计算功能"
   ```

3. **分步迭代**
   ```
   第一步: "开发基础框架"
   第二步: "添加数据库支持"
   第三步: "添加图表显示"
   ```

### Q4: 如何查看 AI 的思考过程？

日志面板会实时显示 AI 的思考过程：

```
🧠 阶段 1/3: 需求分析
   📋 需求长度: 128 字符
   🎯 项目类型: desktop_app
   ✓ 需求分析完成

🏗️ 阶段 2/3: 架构设计 + 代码生成
   🤖 LLM 思考中...
   📊 代码大小: 16,294 字符
   ✓ 代码生成完成

💾 阶段 3/3: 文件写入 + 项目完成
   ✓ main.py (8,000+ 字符)
   ✓ config.yaml
   ✓ README.md
   ✓ requirements.txt
```

### Q5: 如何停止生成过程？

点击 **停止生成** 按钮（如果可用）或关闭并重启 GUI。

### Q6: 生成的代码在哪？

所有生成的项目都在 `workspace/` 目录下：

```
workspace/
├── calculator/          ← 最新生成的项目
├── text_editor/         ← 之前的项目
├── modbus_monitor/      ← 更早的项目
└── ...
```

### Q7: 如何清空对话历史？

点击对话框的 **清空对话** 按钮。

### Q8: 如何切换对话会话？

点击左上角的会话 Tab 可以切换不同的对话。

### Q9: 支持哪些编程语言？

IAS 主要生成 **Python + PySide6** 代码，但也支持：
- 纯 Python 脚本
- 数据分析脚本
- Web 应用（Flask/FastAPI）
- 命令行工具

### Q10: 如何反馈 Bug 或提出建议？

1. 访问 [GitHub Issues](https://github.com/xiaowulai-s/AI_Agent/issues)
2. 搜索是否已有类似问题
3. 创建新 Issue，包含：
   - 问题描述
   - 复现步骤
   - 错误日志
   - 系统环境

---

## 下一步

完成本教程后，你可以：

1. 📖 阅读 [对话式界面完整指南](docs/CHAT_GUIDE.md)
2. 🔄 学习 [迭代修改功能](docs/ITERATION_QUICKREF.md)
3. 🧠 了解 [AI 思考过程显示](docs/LOG_ENHANCEMENT.md)
4. 🛠️ 探索 [AI 工具集](docs/TOOLS_GUIDE.md)
5. 🔌 开发 [自定义插件](docs/PLUGIN_DEVELOPMENT.md)

---

## 相关资源

- 📚 [完整文档](docs/README.md)
- 💬 [GitHub Discussions](https://github.com/xiaowulai-s/AI_Agent/discussions)
- 🐛 [报告 Bug](https://github.com/xiaowulai-s/AI_Agent/issues)
- ⭐ [给个 Star](https://github.com/xiaowulai-s/AI_Agent)

---

**祝你使用愉快！** 🎉

如有问题，请随时在 GitHub 上提问。
