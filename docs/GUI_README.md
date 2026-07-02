# IAS GUI 启动指南

## 快速启动

### 方法 1: 使用启动脚本（推荐）

双击运行 `start_ias_gui.bat` 文件。

### 方法 2: 命令行启动

```bash
# Windows Command Prompt
set STEPFUN_API_KEY=uyrtfBJIXgt9b939XH8JIyaDze4V47dJRFoPPT0yDBwsRW5vLaX64M9hgpJhdXLs
.venv/Scripts/python.exe -m ias gui

# 或 PowerShell
$env:STEPFUN_API_KEY='uyrtfBJIXgt9b939XH8JIyaDze4V47dJRFoPPT0yDBwsRW5vLaX64M9hgpJhdXLs'
.venv/Scripts/python.exe -m ias gui
```

### 方法 3: 使用离线模式（无需 API Key）

```bash
.venv/Scripts/python.exe -m ias gui
# 然后在 GUI 中勾选"离线模式"复选框
```

## 配置信息

### 当前配置

**Provider**: StepFun (阶跃星辰)
- **API Key**: `STEPFUN_API_KEY` 环境变量
- **Base URL**: `https://api.stepfun.com/step_plan`
- **Model**: `step-3.5-flash-2603`
- **Timeout**: 180 秒

**降级链**: `stepfun → qwen → openai → ollama → mock`

### 配置文件

- **主配置**: `config/provider.yaml`
- **应用配置**: `config/config.yaml`

## GUI 功能

### 主界面

```
┌─────────────────────────────────────────────────────────┐
│ Industrial AI Agent Studio                              │
├─────────────────────────────────────────────────────────┤
│ 需求描述:                                               │
│ ┌─────────────────────────────────────────────────────┐ │
│ │ 输入工业软件需求...                                 │ │
│ └─────────────────────────────────────────────────────┘ │
│ [✓] 离线模式  模型: stepfun / step-3.5-flash-2603      │
│ 工作区: [路径...]  [浏览...]          [▶ 生成项目]      │
├─────────────────────────────────────────────────────────┤
│ ┌─────────────┐ ┌─────────────────────────────────────┐ │
│ │  文件树      │ │  代码查看器                          │ │
│ │             │ │                                      │ │
│ │  main.py    │ │  (显示生成的代码)                     │ │
│ │  README.md  │ │                                      │ │
│ └─────────────┘ └─────────────────────────────────────┘ │
├─────────────────────────────────────────────────────────┤
│ 日志面板                                                 │
└─────────────────────────────────────────────────────────┘
```

### 菜单

**文件 (F)**
- 新建工作区 (Ctrl+N)
- 打开目录... (Ctrl+O)
- 退出 (Ctrl+Q)

**设置 (S)**
- Provider 配置...

**帮助 (H)**
- 关于

### 工具栏

- ▶ 运行 (F5)
- ■ 停止 (Shift+F5)
- ⚙ 设置

### 设置对话框

三个标签页：
1. **Provider 配置** - 管理 LLM Provider
2. **项目模板** - 浏览可用模板
3. **协议规格** - 查看通信协议

## 使用示例

### 生成一个游戏

1. 在"需求描述"框中输入：
   ```
   开发一个五子棋游戏
   ```

2. 选择工作区（默认 `workspace/gomoku`）

3. 取消勾选"离线模式"以使用 StepFun API

4. 点击"生成项目"或按 F5

5. 等待生成完成（约 60 秒）

6. 在 Tab 中查看生成的文件

### 运行生成的项目

```bash
# 进入工作区
cd workspace/gomoku

# 运行游戏
.venv/Scripts/python.exe main.py
```

## 测试项目

已生成并验证的项目：

| 项目 | 路径 | 状态 |
|------|------|------|
| 五子棋 | workspace/gomoku_test | ✅ |
| 中国象棋 | workspace/chinese_chess_test | ✅ |
| 黑白棋 | workspace/reversi_test | ✅ |
| 俄罗斯方块 | workspace/tetris_test | ✅ |
| 贪吃蛇 | workspace/snake_game_test | ✅ |
| 程序员计算器 | workspace/programmer_calculator | ✅ |

## 故障排除

### GUI 无法启动

1. **检查 Python 环境**
   ```bash
   .venv/Scripts/python.exe --version
   # 应该显示 Python 3.12.x
   ```

2. **检查 PySide6 安装**
   ```bash
   .venv/Scripts/python.exe -c "import PySide6; print(PySide6.__version__)"
   ```

3. **检查依赖**
   ```bash
   .venv/Scripts/python.exe -m pip list | findstr PySide6
   ```

### API 调用失败

1. **检查环境变量**
   ```bash
   echo %STEPFUN_API_KEY%
   # 应该显示密钥
   ```

2. **检查网络连接**
   ```bash
   ping api.stepfun.com
   ```

3. **切换到离线模式**
   - 勾选 GUI 中的"离线模式"复选框
   - 使用 MockProvider 进行测试

### 生成失败

1. **查看日志面板** - GUI 底部会显示详细日志

2. **检查配置文件**
   ```bash
   cat config/provider.yaml
   ```

3. **验证 API Key**
   - 确保 `STEPFUN_API_KEY` 环境变量已设置
   - 或使用设置对话框重新配置

## 性能指标

- **简单文本请求**: ~1 秒
- **变量生成**: ~5 秒
- **代码生成**: ~46 秒
- **平均项目生成**: ~60 秒

## 技术支持

- 详细测试报告: `GUI_TEST_REPORT.md`
- 程序员计算器测试: `PROGRAMMER_CALCULATOR_TEST.md`
