# IAS GUI 启动方法

## 方式 1: 直接启动（推荐）

打开命令提示符（cmd 或 PowerShell），运行：

```bash
# 设置环境变量
set STEPFUN_API_KEY=uyrtfBJIXgt9b939XH8JIyaDze4V47dJRFoPPT0yDBwsRW5vLaX64M9hgpJhdXLs

# 启动 IAS GUI
.venv\Scripts\python.exe -m ias gui
```

或者使用 PowerShell：
```powershell
$env:STEPFUN_API_KEY='uyrtfBJIXgt9b939XH8JIyaDze4V47dJRFoPPT0yDBwsRW5vLaX64M9hgpJhdXLs'
.venv\Scripts\python.exe -m ias gui
```

## 方式 2: 离线模式（无需 API Key）

```bash
# 直接启动，然后在 GUI 中勾选"离线模式"
.venv\Scripts\python.exe -m ias gui
```

## 方式 3: 使用 Wrapper 脚本

```bash
# 使用 StepFun 配置的 wrapper
.venv\Scripts\python.exe run_ias_stepfun.py gui
```

## 如果遇到问题

### 问题：批处理文件乱码
**原因**: 编码问题  
**解决**: 不要双击运行 `.bat` 文件，使用命令行启动（见方式 1）

### 问题：ModuleNotFoundError
**解决**: 确保在项目根目录（`d:\Demo\AI_Agent`）下运行命令

### 问题：API Key 错误
**解决**: 使用离线模式，或在设置对话框中配置自己的 API Key

## 快速测试

启动 GUI 后：
1. 在"需求描述"输入：`开发一个计算器`
2. 工作区：`workspace/test_calc`
3. 勾选"离线模式"
4. 点击"生成项目"
5. 查看生成的代码
