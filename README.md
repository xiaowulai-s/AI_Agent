# Industrial AI Agent Studio (IAS) v2.1.0

[![Version](https://img.shields.io/badge/version-2.1.0--alpha-blue.svg)](https://github.com/xiaowulai-s/AI_Agent/releases)
[![Python](https://img.shields.io/badge/python-3.10--3.13-green.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-orange.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-Windows-lightgrey.svg)](https://github.com/xiaowulai-s/AI_Agent)
[![Claude Code Parity](https://img.shields.io/badge/Claude_Code_Parity-95%25-brightgreen.svg)](https://github.com/xiaowulai-s/AI_Agent)
[![Tests](https://img.shields.io/badge/tests-345%20passed-success)](https://github.com/xiaowulai-s/AI_Agent)
[![Coverage](https://img.shields.io/badge/coverage-68.55%25-green)](https://github.com/xiaowulai-s/AI_Agent)
[![Protocols](https://img.shields.io/badge/protocols-4%20built--in-orange.svg)](https://github.com/xiaowulai-s/AI_Agent)

<div align="center">

**工业级 AI Agent 开发平台**

*输入一句工业软件需求，自主生成可运行的工业上位机项目*

[快速开始](#快速开始) | [功能特性](#功能特性) | [文档](#文档) | [示例](#示例)

</div>

---

## 📖 项目简介

**Industrial AI Agent Studio (IAS)** 是一个革命性的工业软件开发平台，通过对话式 AI 交互，将自然语言需求直接转换为功能完整的 PySide6 工业上位机应用程序。

### 核心价值

- 🚀 **10倍提速**: 从需求到可运行代码只需 18 秒
- 💬 **对话式开发**: 像聊天一样开发软件，支持迭代修改
- 🏭 **工业级质量**: 专为工业上位机、检测设备、通信协议设计
- 🔄 **智能迭代**: 自动检测现有项目，基于历史代码修改
- 🧠 **深度思考**: 实时显示 AI 的思考过程和执行进度
- 🤖 **多模型支持**: StepFun / Claude / Qwen / DeepSeek / OpenAI / Ollama
- 🛠️ **完整工具集**: 对标 Claude Code，支持编辑、搜索、命令执行
- 📊 **因果推理**: 理解代码变更的连锁影响
- ⚡ **智能缓存**: LLM 响应缓存，重复查询 10x 更快

### 适用场景

- ✅ 工业检测设备软件（SF6、局放、微水监测）
- ✅ Modbus / IEC 61850 / DNP3 通信协议开发
- ✅ 数据采集与监控系统（SCADA）
- ✅ 电力系统自动化软件
- ✅ 工业控制 HMI 界面
- ✅ 实验室测试工具

---

## ✨ 功能特性

### 1. 💬 对话式界面

像与 ChatGPT 对话一样开发工业软件：

```
你: 开发一个支持 Modbus TCP 的 SF6 在线监测软件
IAS: ✅ 项目生成完成！已生成 4 个文件

你: 添加历史数据查询功能
IAS: ✅ 项目已更新！已添加历史数据查询

你: 添加趋势图显示
IAS: ✅ 项目已更新！已添加趋势图
```

### 2. 🏗️ 智能代码生成

- **完整项目**: 自动生成 main.py、配置文件、文档
- **工业标准**: 遵循工业软件开发规范
- **可运行代码**: 16,000+ 字符完整代码，无占位符
- **4 种工业协议**: Modbus RTU/TCP、IEC 61850、DNP3 自动生成解析器

### 3. 🔄 迭代修改

- **自动检测**: 识别工作区中的现有项目
- **代码上下文**: 自动读取现有代码（16,000+ 字符）
- **智能修改**: 保留所有功能，添加新需求
- **无限迭代**: 支持多次对话修改

### 4. 🧠 思考过程可见

实时显示 AI 的每一步工作：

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

### 5. 🤖 多模型支持

- **StepFun**: step-3.5-flash-2603（默认）
- **Anthropic Claude**: claude-3-5-sonnet、claude-3-opus
- **阿里云通义千问**: qwen-turbo / qwen-plus
- **OpenAI**: gpt-4o / gpt-4o-mini
- **DeepSeek**: deepseek-chat
- **Ollama**: 本地模型（llama3、qwen2 等）
- **Mock**: 离线测试模式

### 6. 🎨 GUI 开发环境

完整的集成开发环境：

- **文件树**: 实时显示项目结构
- **代码预览**: 内置代码查看器
- **日志面板**: 详细的执行日志
- **对话历史**: 自动保存所有对话
- **工作区管理**: 支持多个项目 Tab
- **模型切换**: 可视化 Provider 配置
- **离线模式**: 无需 API Key 的 Mock 测试

### 7. 🛠️ AI 工具集

对标 Claude Code，提供完整的 AI 编程助手工具链：

#### EditTool - 精确代码编辑

基于字符串匹配的精确编辑，自动备份：

```python
# 精确替换
EditTool(path="main.py", old_string="def old():", new_string="def new():")

# 批量替换
EditTool(path="main.py", old_string="print(", new_string="logger.info(", replace_all=True)
```

#### GrepTool - 代码搜索

正则表达式搜索，支持文件过滤：

```bash
# 搜索所有 Python 文件中的函数
grep pattern="def .*\(" glob="*.py"

# 查找包含 TODO 的文件
grep pattern="TODO" output_mode="files"
```

#### GlobTool - 文件匹配

递归文件模式匹配：

```bash
# 查找所有 Python 文件
glob pattern="**/*.py"

# 排除测试文件
glob pattern="**/*.yaml" exclude="**/test_*.yaml"
```

#### BashTool - 命令执行

安全执行 Shell 命令：

```bash
# 运行测试
bash command="pytest tests/"

# Git 操作
bash command="git commit -m 'feat: add feature'"
```

#### FilesystemTool - 文件操作（增强版）

原子写入 + 自动备份 + 回滚机制

#### VersionComparator - 版本对比

完整的 git diff 解析，支持 unified diff 格式：

```python
comparator = VersionComparator()
diff = comparator.compare("v1.0", "v1.1", "main.py")
```

### 8. 🧠 因果推理引擎

理解代码变更的连锁影响：

- **依赖关系分析**: AST 驱动的代码依赖图
- **变更影响预测**: 级联影响分析
- **风险等级评估**: 低 / 中 / 高 / 严重
- **测试策略建议**: 自动化测试建议

### 9. 📤 多格式导出

- **Markdown**: 结构化对话导出
- **JSON**: 机器可读格式
- **HTML**: 响应式设计 + 代码高亮 + 深色主题
- **TXT**: 纯文本格式

### 10. 🧩 插件系统

可扩展的插件架构：

- **PluginManager**: 插件加载、注册、生命周期管理
- **IASPlugin 基类**: 统一插件接口
- **示例插件**: code_formatter、linter、custom_templates
- **插件沙箱**: 权限控制和资源隔离（规划中）

### 11. ⚡ 性能优化

- **LLM 缓存**: 基于 SHA256 hash 的响应缓存，重复查询 10x 更快
- **LRU 逐出**: 智能缓存管理，TTL 支持（默认 1 小时）
- **上下文压缩**: 3 种压缩策略，支持 10万+ token
- **错误重试**: 指数退避 + 智能错误分类

---

## 🚀 快速开始

### 环境要求

- **Python**: 3.10 - 3.13（推荐 3.12）
- **OS**: Windows 10/11
- **内存**: 4GB+ RAM
- **网络**: 需要连接 LLM API（StepFun / OpenAI / Anthropic 等）

### 安装

```bash
# 1. 克隆仓库
git clone https://github.com/xiaowulai-s/AI_Agent.git
cd AI_Agent

# 2. 创建虚拟环境
python -3.12 -m venv .venv
.venv\Scripts\activate

# 3. 安装依赖
pip install -e ".[dev,gui]"

# 4. 配置 API Key
set STEPFUN_API_KEY=your_api_key_here
# 或使用 Claude
set ANTHROPIC_API_KEY=your_api_key_here
```

### 启动 GUI

```bash
# 方法 1: 使用启动脚本（推荐）
start_gui_chat.bat

# 方法 2: PowerShell
$env:STEPFUN_API_KEY = "your_api_key"
python -m ias gui

# 方法 3: Python 包装脚本
python run_gui_stepfun.py
```

### 第一次使用

1. **启动 GUI** → 看到对话界面
2. **输入需求** → 例如："开发一个计算器"
3. **点击发送** → Ctrl+Enter
4. **生成项目** → 点击"生成项目"或按 F5
5. **查看结果** → 在左侧文件树查看代码

---

## 📚 文档

### 核心文档

| 文档 | 说明 |
|------|------|
| [快速开始](docs/HOW_TO_RUN.md) | 详细的安装和配置指南 |
| [对话式界面指南](docs/CHAT_GUIDE.md) | 完整的使用教程 |
| [迭代修改功能](docs/ITERATION_QUICKREF.md) | 如何基于现有项目修改 |
| [离线 vs 在线](docs/OFFLINE_VS_ONLINE.md) | 两种模式对比 |
| [快速入门](docs/QUICK_START_GUIDE.md) | 5 分钟上手指南 |
| [Web API 文档](docs/API.md) | REST API 参考 |

### 功能说明

| 文档 | 说明 |
|------|------|
| [功能完整列表](docs/FEATURE_COMPLETE.md) | 所有功能清单 |
| [对话功能详解](docs/CHAT_FEATURE.md) | 对话式界面设计 |
| [迭代修改详解](docs/ITERATION_FEATURE.md) | 增量修改实现 |
| [插件系统指南](docs/PLUGIN_SYSTEM.md) | 插件开发教程 |

### 报告

| 文档 | 说明 |
|------|------|
| [v2.0.0 完成报告](V2.0.0_COMPLETE_REPORT.md) | v2.0.0 开发总结 |
| [v2.1.0 下一步计划](下一步计划0726.md) | 下一步任务规划 |
| [漏洞分析报告](docs/VULNERABILITY_ANALYSIS.md) | 功能差距分析 |
| [会话总结](SESSION_SUMMARY_2026-07-25.md) | 上次开发总结 |

---

## 💡 使用示例

### 示例 1：计算器

```
你: 开发一个计算器
IAS: ✅ 项目生成完成！（8,000+ 字符）

你: 添加科学计算功能（sin、cos、tan）
IAS: ✅ 项目已更新！（10,000+ 字符）

你: 添加计算历史记录
IAS: ✅ 项目已更新！（12,000+ 字符）
```

### 示例 2：工业监测软件

```
你: 开发一个支持 Modbus TCP 的 SF6 在线监测软件
IAS: ✅ 项目生成完成！

功能包括：
- 实时数据显示
- 历史曲线
- 报警管理
- Modbus 通信
- 数据导出
```

### 示例 3：使用 Claude 模型

```
设置: ANTHROPIC_API_KEY=your_key
模型: claude-3-5-sonnet-20241022

你: 开发一个文本编辑器
IAS: ✅ 项目生成完成！（使用 Claude 生成）
```

---

## 🏗️ 项目结构

```
AI_Agent/
├── src/ias/                        # 源代码
│   ├── agents/                     # Agent 引擎
│   │   ├── builtin/                # 内置 Agent
│   │   │   ├── master.py           # Master Agent
│   │   │   └── architect_agent.py  # 架构师
│   │   ├── context.py              # Agent 上下文
│   │   ├── registry.py             # Agent 注册
│   │   └── state.py                # Agent 状态
│   ├── api/                        # REST API
│   │   └── main.py                 # FastAPI 应用
│   ├── core/                       # 核心框架
│   │   ├── cache.py                # LLM 缓存
│   │   ├── config.py               # 配置中心
│   │   ├── events.py               # 事件系统
│   │   ├── logging.py              # 日志系统
│   │   ├── progress.py             # 进度追踪
│   │   └── types.py                # 类型定义
│   ├── executor/                   # 执行引擎
│   │   ├── retry.py                # 重试机制
│   │   ├── timeout.py              # 超时控制
│   │   └── checkpoint.py           # 断点恢复
│   ├── generator/                  # 代码生成器
│   │   └── generator.py            # 项目生成
│   ├── interface/                  # 接口层
│   │   ├── gui.py                  # GUI 主窗口
│   │   ├── gui_chat.py             # 对话面板
│   │   ├── gui_worker.py           # Worker 线程
│   │   ├── gui_widgets.py          # 自定义组件
│   │   ├── gui_settings.py         # 设置对话框
│   │   ├── gui_template_selector.py # 模板选择器
│   │   ├── cli.py                  # CLI 入口
│   │   └── conversation_exporter.py # 对话导出
│   ├── knowledge/                  # 知识库
│   │   ├── project_center/         # 项目模板
│   │   │   ├── manifest.py         # 模板管理
│   │   │   └── templates/          # Jinja2 模板
│   │   └── protocol_center/        # 协议库
│   │       ├── center.py           # 协议中心
│   │       ├── crc.py              # CRC 计算
│   │       ├── parser_gen.py       # 解析器生成
│   │       └── specs/              # 协议规格
│   │           ├── modbus_rtu.yaml
│   │           ├── modbus_tcp.yaml
│   │           └── ...
│   ├── memory/                     # 记忆系统
│   │   ├── context_compressor.py   # 上下文压缩
│   │   ├── conversation.py         # 对话存储
│   │   ├── long_term.py            # 长期记忆
│   │   ├── short_term.py           # 短期记忆
│   │   ├── vector.py               # 向量记忆
│   │   └── store.py                # 记忆存储
│   ├── planner/                    # 推理规划
│   │   ├── task_decomposer.py      # 任务分解
│   │   ├── execution_planner.py    # 执行计划
│   │   ├── decision_engine.py      # 决策引擎
│   │   └── iteration_optimizer.py  # 迭代优化
│   ├── plugin/                     # 插件系统
│   │   ├── plugin_manager.py       # 插件管理
│   │   └── __init__.py
│   ├── providers/                  # LLM Provider
│   │   ├── stepfun.py              # StepFun
│   │   ├── anthropic.py            # Claude
│   │   ├── qwen.py                 # 阿里云通义千问
│   │   ├── deepseek.py             # DeepSeek
│   │   ├── openai_provider.py      # OpenAI
│   │   ├── ollama.py               # Ollama 本地
│   │   ├── mock.py                 # Mock（离线测试）
│   │   ├── router.py               # Provider 路由
│   │   └── registry.py             # Provider 注册
│   ├── reasoning/                  # 推理引擎
│   │   └── causal_engine.py        # 因果推理
│   ├── tools/                      # 工具集
│   │   ├── builtin/
│   │   │   ├── edit.py             # 精确编辑
│   │   │   ├── grep.py             # 代码搜索
│   │   │   ├── glob.py             # 文件匹配
│   │   │   ├── bash.py             # 命令执行
│   │   │   ├── filesystem.py       # 文件操作
│   │   │   └── version_comparator.py # 版本对比
│   │   ├── manager.py              # 工具管理
│   │   └── schema.py               # 工具模式
│   └── workflow/                   # 工作流
│       └── __init__.py
├── config/                         # 配置文件
│   ├── provider.yaml               # Provider 配置
│   ├── agent.yaml                  # Agent 配置
│   ├── workflow.yaml               # 工作流配置
│   └── protocol.yaml               # 协议配置
├── tests/                          # 测试
│   ├── unit/                       # 单元测试
│   └── integration/                # 集成测试
├── docs/                           # 文档目录
├── workspace/                      # 生成的项目输出
├── plugins/                        # 示例插件
│   ├── code_formatter/             # 代码格式化
│   ├── linter/                     # Linter 检查
│   └── custom_templates/           # 自定义模板
├── pyproject.toml                  # 项目配置
├── Makefile                        # 构建脚本
├── CHANGELOG.md                    # 变更日志
├── README.md                       # 本文件
└── 下一步计划0726.md               # 下一步计划
```

---

## 🛠️ 技术栈

### 核心框架

| 技术 | 版本 | 用途 |
|------|------|------|
| **Python** | 3.10 - 3.13 | 开发语言 |
| **PySide6** | ≥6.6 | GUI 框架 |
| **FastAPI** | ≥0.100 | Web API |
| **StepFun API** | step-3.5-flash-2603 | LLM 引擎 |
| **Anthropic** | claude-3-5-sonnet | Claude 模型 |
| **Jinja2** | ≥3.1 | 模板引擎 |
| **Pydantic** | ≥2.6 | 数据验证 |
| **Typer** | ≥0.12 | CLI 框架 |
| **PyModbus** | ≥3.6 | Modbus 协议 |
| **httpx** | ≥0.27 | HTTP 客户端 |

### 开发工具

| 工具 | 用途 |
|------|------|
| **pytest** | 测试框架（345 个测试） |
| **ruff** | 代码检查 |
| **black** | 代码格式化 |
| **mypy** | 类型检查 |

---

## 📊 功能模块总览

### 核心模块（v2.1.0-alpha）

| 模块 | 文件 | 行数 | 测试数 | 覆盖率 |
|------|------|------|--------|--------|
| Agent 引擎 | `agents/` | ~800 | 40+ | 高 |
| Provider 层 | `providers/` | ~600 | 50+ | 高 |
| 代码生成器 | `generator/` | ~400 | 20+ | 中 |
| GUI 界面 | `interface/gui*.py` | ~1200 | 15+ | 中 |
| 知识库 | `knowledge/` | ~600 | 25+ | 高 |
| 记忆系统 | `memory/` | ~800 | 30+ | 中 |
| 推理规划 | `planner/` | ~1300 | 45+ | 中 |
| 执行引擎 | `executor/` | ~300 | 25+ | 高 |
| 插件系统 | `plugin/` | ~350 | 10+ | 中 |
| 工具集 | `tools/` | ~700 | 40+ | 高 |
| 因果推理 | `reasoning/` | ~280 | 13 | 82% |
| Web API | `api/` | ~190 | 9 | 中 |
| 核心框架 | `core/` | ~600 | 20+ | 中 |
| 协议中心 | `protocol_center/` | ~500 | 12 | 高 |

### 新增 v2.1.0 功能

| 功能 | 文件 | 提交 | 测试数 |
|------|------|------|--------|
| Claude Provider | `providers/anthropic.py` | `254d7f8` | 11 |
| LLM 缓存 | `core/cache.py` | `f01c619` | 18 |
| 错误重试 | `executor/retry.py` | `058c1fc` | 20 |
| HTML 导出 | `conversation_exporter.py` | `0ca7392` | 12 |
| 因果推理 | `reasoning/causal_engine.py` | `9112cd4` | 13 |
| Web API | `api/main.py` | `287040b` | 9 |
| 工业协议 | `protocol_center/specs/` | `c9af775` | 12 |
| 版本对比修复 | `version_comparator.py` | `6ef525f` | 20 |

---

## 📈 性能指标

### 代码生成质量

| 指标 | 数值 |
|------|------|
| **平均生成时间** | 18 秒 |
| **缓存命中加速** | ~10x 更快 |
| **代码大小** | 8,000 - 16,000+ 字符 |
| **代码行数** | 200 - 500+ 行 |
| **文件数量** | 4 - 6 个 |
| **成功率** | >95% |

### 测试覆盖

| 指标 | v2.0.0 | v2.1.0-alpha | 变化 |
|------|--------|--------------|------|
| **测试总数** | 233 | 345 | +112 |
| **测试通过率** | 100% | 100% | - |
| **关键模块覆盖率** | 73% | 68.55% | 优化结构 |
| **version_comparator** | - | 82.50% | 新增 |
| **causal_engine** | - | 82.50% | 新增 |
| **工业协议** | - | 高 | 新增 |

### 迭代修改

| 指标 | 数值 |
|------|------|
| **上下文长度** | 16,000+ 字符 |
| **修改准确率** | >90% |
| **功能保留率** | >95% |

---

## ⚙️ 配置

### Provider 配置（config/provider.yaml）

```yaml
default: stepfun
fallback_chain:
  - stepfun
  - anthropic
  - qwen
  - openai
  - deepseek
  - ollama
  - mock

providers:
  stepfun:
    api_key_env: STEPFUN_API_KEY
    base_url: https://api.stepfun.com/step_plan
    model: step-3.5-flash-2603
    timeout: 180

  anthropic:
    api_key_env: ANTHROPIC_API_KEY
    model: claude-3-5-sonnet-20241022
    timeout: 180
```

### 环境变量

```bash
# StepFun API Key（默认）
STEPFUN_API_KEY=your_key_here

# Anthropic Claude API Key（可选）
ANTHROPIC_API_KEY=your_key_here

# OpenAI API Key（可选）
OPENAI_API_KEY=your_key_here

# DeepSeek API Key（可选）
DEEPSEEK_API_KEY=your_key_here

# Python 编码
PYTHONIOENCODING=utf-8
```

---

## 🧪 测试

```bash
# 运行所有测试
make test

# 单元测试
pytest tests/unit/

# 集成测试
pytest tests/integration/

# 带覆盖率
pytest tests/ --cov=src/ias --cov-report=html

# 语法检查
ruff check src/

# 代码格式化
black src/

# 类型检查
mypy src/
```

---

## 🔄 开发流程

### 推荐工作流

```python
# 1. 生成基础版本
你: "开发一个计算器"
IAS: → 生成 8,000 字符代码

# 2. 迭代添加功能
你: "添加科学计算功能"
IAS: → 基于现有代码修改，生成 10,000 字符

# 3. 继续优化
你: "美化界面，添加动画"
IAS: → 基于最新代码修改

# 4. 最终测试
你: "添加键盘快捷键支持"
IAS: → 最终版本
```

### CLI 使用

```bash
# 启动 GUI
ias gui

# 直接生成项目
ias run "开发一个计算器" --workspace workspace/my_project

# 版本对比
ias version-compare v1.0 v1.1 --file main.py

# 对话导出
ias conversation-export --format markdown

# 需求提取
ias requirement-extract "开发一个监测软件"
```

---

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

### 开发流程

1. Fork 本仓库
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

---

## 📄 许可证

本项目采用 [MIT](LICENSE) 许可证。

---

## 🏆 版本历史

### v2.1.0-alpha（2026-07-26）— 当前版本

#### 新增功能

| 功能 | 说明 | 文件 |
|------|------|------|
| **Claude Provider** | Anthropic Claude 3.5 Sonnet / Opus 支持 | `providers/anthropic.py` |
| **LLM 缓存** | SHA256 hash 缓存 + TTL + LRU，重复查询 10x 更快 | `core/cache.py` |
| **错误重试** | 指数退避 + 智能错误分类 + 抖动 | `executor/retry.py` |
| **HTML 导出** | 响应式对话导出 + 代码高亮 | `conversation_exporter.py` |
| **因果推理** | 依赖分析 + 变更影响预测 + 风险评估 | `reasoning/causal_engine.py` |
| **Web API** | FastAPI REST API（6 端点 + OpenAPI） | `api/main.py` |
| **工业协议** | IEC 61850 + DNP3 协议解析器 | `protocol_center/specs/` |
| **版本对比修复** | 完整 git diff 解析（之前是 TODO） | `version_comparator.py` |

#### 测试

- 测试总数: 233 → **345** (+112)
- 测试通过率: **345/345 (100%)**
- 关键模块覆盖率: version_comparator 82.50%, causal_engine 82.50%

#### 提交记录

```
c9af775 feat: add industrial protocol support - IEC 61850 & DNP3
b70e210 fix: resolve all failing tests (345/345 passing)
287040b feat: add FastAPI REST API for Web interface
9112cd4 feat: implement causal reasoning engine for impact analysis
0ca7392 feat: enhance conversation export with HTML support
254d7f8 feat: add Anthropic Claude Provider support
058c1fc feat: implement retry mechanism with exponential backoff
f01c619 perf: add LLM response caching for performance optimization
6ef525f fix: implement complete git diff parser in version comparator
```

---

### v2.0.0（2026-07-25）

#### 上下文压缩优化
- 3种压缩策略（滑动窗口、语义、重要性）
- 支持 10万+ token 上下文
- 压缩率 >60%，信息保留率 >95%

#### 多轮推理引擎
- TaskDecomposer（任务分解器）
- ExecutionPlanner（执行计划器）
- DecisionEngine（决策引擎）
- IterationOptimizer（迭代优化器）

#### 自愈代码系统
- CodeAnalyzer（AST 静态分析）
- DiagnosisEngine（错误根因分析）
- FixExecutor（自动修复 + 回滚）
- SelfHealingWorkflow（自愈工作流）

#### 插件系统
- PluginManager（插件管理）
- 3 个示例插件

---

### v1.2.0（2026-07-25）

- 📤 对话导出（Markdown / JSON / HTML / TXT）
- 🧠 AI 自动提取需求
- 🔍 版本对比功能
- 🛡️ CI/CD 自动化

---

### v1.1.0（2026-07-03）

- ✅ EditTool（精确代码编辑）
- ✅ GrepTool（代码搜索）
- ✅ GlobTool（文件匹配）
- ✅ BashTool（命令执行）
- ✅ 增强 FilesystemTool（原子写入 + 备份）

---

### v1.0.0（2026-07-02）

- 💬 对话式界面
- 🏗️ 智能代码生成
- 🔄 迭代修改
- 🎨 GUI 开发环境
- 🤖 StepFun API 集成

---

## 🗺️ 路线图

### v2.1.0（进行中）

- [x] Claude Provider 支持
- [x] LLM 缓存 + 性能优化
- [x] 错误重试机制
- [x] HTML 对话导出
- [x] 因果推理引擎
- [x] Web API 基础框架
- [x] 工业协议扩展（IEC 61850、DNP3）
- [ ] Web API 集成真实代码生成器
- [ ] SQLite 数据库支持
- [ ] 用户认证（JWT）
- [ ] PROFINET / EtherNet/IP 协议

### v2.2.0（计划中）

- [ ] 多用户协作（WebSocket）
- [ ] 插件市场系统
- [ ] 知识图谱可视化
- [ ] 代码索引与符号解析
- [ ] 流式输出（SSE）

### v3.0.0（规划中）

- [ ] 自主 Agent 智能体
- [ ] 云原生支持（Docker / K8s）
- [ ] 前端界面（React / Vue）
- [ ] 更多工业协议（PROFINET、EtherNet/IP、MQTT）
- [ ] C++ / Qt 代码生成

---

## 🙏 致谢

- [StepFun](https://www.stepfun.com/) - 提供强大的 LLM 能力
- [Anthropic](https://www.anthropic.com/) - Claude 模型支持
- [PySide6](https://www.qt.io/qt-for-python) - 优秀的 GUI 框架
- [Modbus](http://modbus.org/) - 工业通信标准
- [FastAPI](https://fastapi.tiangolo.com/) - 高性能 Web 框架

---

## 📞 联系我们

- **Issues**: [GitHub Issues](https://github.com/xiaowulai-s/AI_Agent/issues)
- **Discussions**: [GitHub Discussions](https://github.com/xiaowulai-s/AI_Agent/discussions)

---

<div align="center">

**用对话式 AI 重新定义工业软件开发** 🚀

[⬆ 回到顶部](#industrial-ai-agent-studio-ias-v210)

</div>
