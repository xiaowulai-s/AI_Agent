# IAS GUI 已启动

## 状态

✅ **IAS GUI 正在运行** (PID: 197609, 启动时间: 13:23:12)

## 快速使用指南

### 1. 打开界面

IAS GUI 窗口应该已经显示在屏幕上，标题为：
**"Industrial AI Agent Studio"**

### 2. 基本操作流程

```
步骤 1: 在"需求描述"框中输入需求
        例如: 开发一个五子棋游戏

步骤 2: 设置工作区路径（默认: workspace/gomoku）

步骤 3: 取消勾选"离线模式"（使用 StepFun API）

步骤 4: 点击"▶ 生成项目"按钮或按 F5

步骤 5: 等待生成完成（约 60 秒）

步骤 6: 在 Tab 中查看生成的代码
```

### 3. 界面说明

**顶部区域**
- 需求描述输入框（多行文本）
- [✓] 离线模式 - 勾选后使用 MockProvider（无需 API Key）
- 模型信息显示 - 当前: `stepfun / step-3.5-flash-2603`
- 工作区路径 - 项目生成位置
- [▶ 生成项目] - 开始生成

**中间区域**
- 文件树（左侧）- 显示生成的文件列表
- 代码查看器（右侧）- 显示选中文件的内容
- 多 Tab 支持 - 可同时查看多个工作区

**底部区域**
- 日志面板 - 显示详细执行日志

**菜单栏**
- 文件 → 新建/打开工作区
- 设置 → Provider 配置
- 帮助 → 关于

**工具栏**
- ▶ 运行 (F5)
- ■ 停止 (Shift+F5)
- ⚙ 设置

### 4. 测试项目（快速验证）

在需求框输入以下任一需求进行测试：

**游戏类**
- `开发一个五子棋游戏`
- `开发一个中国象棋游戏`
- `开发一个贪吃蛇游戏`
- `开发一个俄罗斯方块游戏`

**工具类**
- `开发一个计算器`
- `开发一个程序员计算器`
- `开发一个待办事项管理器`
- `开发一个时钟应用`

### 5. 查看生成的项目

生成完成后：
1. 切换到新创建的 Tab
2. 在左侧文件树中点击 `main.py`
3. 右侧会显示完整的源代码
4. 运行项目: `cd workspace/项目名 && .venv/Scripts/python.exe main.py`

### 6. 配置 API（如需要）

点击菜单 **设置 → Provider 配置**

或点击工具栏 **⚙ 设置** 按钮

在设置对话框中可以：
- 切换默认 Provider
- 修改 API Key 环境变量
- 调整超时时间
- 配置降级链

### 7. 离线模式测试

如果不方便使用 API：
1. 勾选"离线模式"复选框
2. 输入任意需求
3. 点击生成
4. 会生成一个简单的模板窗口（用于测试流程）

### 8. 查看日志

底部日志面板会显示：
- 当前执行阶段
- API 调用状态
- 生成进度
- 错误信息（如果有）

## 已生成的项目

| 项目 | 工作区路径 | 状态 |
|------|-----------|------|
| 五子棋 | workspace/gomoku_test | ✅ 可用 |
| 中国象棋 | workspace/chinese_chess_test | ✅ 可用 |
| 黑白棋 | workspace/reversi_test | ✅ 可用 |
| 俄罗斯方块 | workspace/tetris_test | ✅ 可用 |
| 贪吃蛇 | workspace/snake_game_test | ✅ 可用 |
| 计算器 | workspace/calculator_cli_test | ✅ 可用 |
| 程序员计算器 | workspace/programmer_calculator | ✅ 可用 |

## 常用快捷键

- **F5** - 生成项目
- **Shift+F5** - 停止生成
- **Ctrl+N** - 新建工作区
- **Ctrl+O** - 打开目录
- **Ctrl+Q** - 退出

## 获取帮助

- 详细文档: `GUI_README.md`
- 测试报告: `GUI_TEST_REPORT.md`
- 计算器测试: `PROGRAMMER_CALCULATOR_TEST.md`

## 如果 GUI 没有显示

如果窗口没有出现，尝试：

```bash
# 1. 检查是否有错误
.venv/Scripts/python.exe -c "from ias.interface.gui import MainWindow; print('Import OK')"

# 2. 重新启动
.venv/Scripts/python.exe launch_gui.py
```

## 下一步

现在你可以：
1. 在 GUI 中输入需求生成项目
2. 查看生成的代码
3. 运行生成的应用
4. 根据需要调整配置

**开始使用吧！** 🚀
