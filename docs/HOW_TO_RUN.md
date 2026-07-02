# IAS GUI 快速启动指南

## ✅ 当前状态

- **IAS GUI**: 已测试通过，可以正常运行
- **Python**: 3.12.10
- **PySide6**: 6.11.1
- **LLM Provider**: StepFun (step-3.5-flash-2603)

## 🚀 立即开始

### 方法 1: 使用启动脚本（推荐）

在项目根目录 `d:\Demo\AI_Agent` 打开命令提示符（cmd 或 PowerShell），运行：

```bash
# 设置环境变量
set STEPFUN_API_KEY=uyrtfBJIXgt9b939XH8JIyaDze4V47dJRFoPPT0yDBwsRW5vLaX64M9hgpJhdXLs

# 启动 GUI
.venv\Scripts\python.exe -m ias gui
```

或者使用 PowerShell：
```powershell
$env:STEPFUN_API_KEY='uyrtfBJIXgt9b939XH8JIyaDze4V47dJRFoPPT0yDBwsRW5vLaX64M9hgpJhdXLs'
.venv\Scripts\python.exe -m ias gui
```

### 方法 2: 离线模式（无需 API Key）

```bash
.venv\Scripts\python.exe -m ias gui
```

然后在 GUI 界面中勾选"离线模式"复选框即可。

## 📖 使用流程

### 第一步：输入需求

在顶部"需求描述"框中输入你想要开发的项目，例如：

```
开发一个五子棋游戏
开发一个计算器
开发一个待办事项管理器
开发一个俄罗斯方块游戏
```

### 第二步：设置工作区

"工作区"输入框显示项目生成的位置，默认是 `workspace/项目名`

可以点击"浏览..."按钮选择其他目录

### 第三步：选择模式

- **在线模式**（默认）：取消勾选"离线模式"，使用 StepFun API 生成完整代码
- **离线模式**：勾选"离线模式"，使用 MockProvider 生成简单模板（用于测试）

### 第四步：生成项目

点击"▶ 生成项目"按钮或按 **F5**

等待约 60 秒，IAS 会：
1. 分析需求
2. 生成项目变量
3. 调用 LLM 生成完整代码
4. 创建项目文件

### 第五步：查看结果

生成完成后：
- 新的 Tab 会自动打开
- 左侧显示文件树（main.py, README.md 等）
- 右侧显示选中文件的内容

### 第六步：运行项目

打开命令提示符，进入项目目录：

```bash
cd workspace\项目名
.venv\Scripts\python.exe main.py
```

## 🎮 已生成的项目示例

所有项目都在 `workspace/` 目录下，可以直接运行：

| 项目 | 路径 | 运行命令 |
|------|------|---------|
| 五子棋 | workspace/gomoku_test | `python main.py` |
| 中国象棋 | workspace/chinese_chess_test | `python main.py` |
| 黑白棋 | workspace/reversi_test | `python main.py` |
| 俄罗斯方块 | workspace/tetris_test | `python main.py` |
| 贪吃蛇 | workspace/snake_game_test | `python main.py` |
| 计算器 | workspace/calculator_cli_test | `python main.py` |
| 程序员计算器 | workspace/programmer_calculator | `python main.py` |

## 🎯 界面说明

```
┌──────────────────────────────────────────────────────────────┐
│ Industrial AI Agent Studio                                   │
├──────────────────────────────────────────────────────────────┤
│ 需求描述:                                                     │
│ ┌──────────────────────────────────────────────────────────┐ │
│ │ 输入你的需求...                                           │ │
│ └──────────────────────────────────────────────────────────┘ │
│ [✓] 离线模式  模型: stepfun / step-3.5-flash-2603           │
│ 工作区: [workspace/project]  [浏览...]    [▶ 生成项目]       │
├──────────────────────────────────────────────────────────────┤
│ ┌──────────────┐ ┌─────────────────────────────────────────┐ │
│ │  文件树       │ │  代码查看器                              │ │
│ │              │ │                                          │ │
│ │  main.py  ●  │ │  (点击文件查看代码)                       │ │
│ │  README.md   │ │                                          │ │
│ └──────────────┘ └─────────────────────────────────────────┘ │
├──────────────────────────────────────────────────────────────┤
│ 📋 日志面板（显示生成进度和详细信息）                          │
└──────────────────────────────────────────────────────────────┘
```

### 菜单栏

- **文件 (F)**
  - 新建工作区 (Ctrl+N)
  - 打开目录... (Ctrl+O)
  - 退出 (Ctrl+Q)

- **设置 (S)**
  - Provider 配置...（管理 API 密钥和模型）

- **帮助 (H)**
  - 关于

### 工具栏

- ▶ **运行** (F5) - 开始生成
- ■ **停止** (Shift+F5) - 取消生成
- ⚙ **设置** - 打开设置对话框

## ⚙️ 配置 API Key

### 查看当前配置

GUI 标题栏会显示当前模型：`模型: stepfun / step-3.5-flash-2603`

### 修改配置

1. 点击菜单 **设置 → Provider 配置**
2. 或点击工具栏 ⚙ **设置** 按钮

在设置对话框中可以：
- 切换默认 Provider
- 修改 API Key 环境变量名
- 调整超时时间
- 配置降级链

### 当前配置

```yaml
default: stepfun
providers:
  stepfun:
    api_key_env: STEPFUN_API_KEY
    base_url: https://api.stepfun.com/step_plan
    model: step-3.5-flash-2603
    timeout: 180
```

## 🔧 常见问题

### Q: GUI 窗口没有显示？

**A:** 确保在项目根目录运行命令：
```bash
cd d:\Demo\AI_Agent
.venv\Scripts\python.exe -m ias gui
```

### Q: 提示找不到模块？

**A:** 检查虚拟环境：
```bash
.venv\Scripts\python.exe -c "import PySide6; print('OK')"
```

### Q: API 调用失败？

**A:** 检查环境变量：
```bash
echo %STEPFUN_API_KEY%
```

或者使用离线模式进行测试。

### Q: 生成的项目无法运行？

**A:** 确保已安装依赖：
```bash
cd workspace\项目名
..\..\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### Q: 如何停止 GUI？

**A:** 直接关闭窗口，或在命令行按 Ctrl+C

## 📊 性能参考

| 操作 | 耗时 |
|------|------|
| 启动 GUI | ~3 秒 |
| 生成简单项目 | ~30-60 秒 |
| 生成游戏项目 | ~60-90 秒 |
| API 变量生成 | ~5 秒 |
| API 代码生成 | ~46 秒 |

## 📚 相关文档

- **详细测试报告**: `GUI_TEST_REPORT.md`
- **程序员计算器测试**: `PROGRAMMER_CALCULATOR_TEST.md`
- **项目 README**: `README.md`

## 💡 提示

1. **首次使用建议**：先勾选"离线模式"测试流程
2. **API 配额**：StepFun API 有调用限制，合理使用
3. **生成时间**：复杂项目需要 1-2 分钟，请耐心等待
4. **查看日志**：底部日志面板会显示详细进度
5. **多工作区**：可以同时打开多个 Tab 查看不同项目

## 🎯 下一步

现在你可以：

1. ✅ 启动 GUI（见上方命令）
2. ✏️ 输入你的需求
3. 🚀 点击"生成项目"
4. 👀 查看生成的代码
5. ▶️ 运行你的应用！

**开始创造你的工业软件项目吧！** 🎉
