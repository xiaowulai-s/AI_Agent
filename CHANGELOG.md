# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased] - v2.2.0 计划

### 计划中

- [ ] Web API 集成真实代码生成器
- [ ] SQLite / PostgreSQL 数据库支持
- [ ] 用户认证（JWT Token）
- [ ] WebSocket 实时通信
- [ ] PROFINET / EtherNet/IP 协议支持
- [ ] 多用户协作功能
- [ ] 插件市场系统
- [ ] 自主 Agent 智能体
- [ ] 知识图谱系统
- [ ] 云原生支持（Docker / K8s）

---

## [2.1.0-alpha] - 2026-07-26

### ✨ 新增功能

#### 1. Anthropic Claude Provider 支持
- ✅ 支持 Claude 3.5 Sonnet、Claude 3 Opus、Claude 3 Haiku
- ✅ 消息格式自动转换（system / user / assistant）
- ✅ 流式输出支持
- ✅ 环境变量: `ANTHROPIC_API_KEY`
- ✅ Fallback chain 集成

**文件**: `src/ias/providers/anthropic.py`
**测试**: 11 个测试通过

---

#### 2. LLM 响应缓存（性能优化）
- ✅ 基于 SHA256 prompt hash 的缓存
- ✅ TTL 支持（默认 1 小时）
- ✅ LRU 逐出策略
- ✅ 命中率统计
- ✅ 全局单例模式
- ✅ 集成到所有 OpenAI 兼容 Provider

**预期性能提升**:
- 重复查询: ~10x 更快
- 缓存命中率: ~30-50%（典型使用）
- 整体生成速度: ~15-20% 提升

**文件**: `src/ias/core/cache.py`
**测试**: 18 个测试通过

---

#### 3. 错误重试机制
- ✅ 多种重试策略：固定 / 指数退避 / 线性
- ✅ 智能错误分类（可重试 / 不可重试 / 用户错误）
- ✅ 指数退避 + 随机抖动
- ✅ 重试历史追踪和统计
- ✅ `with_retry` 装饰器和 `retry_with_config` 函数

**文件**: `src/ias/executor/retry.py`
**测试**: 20 个测试通过

---

#### 4. HTML 对话导出
- ✅ 响应式设计 + 代码高亮 + 深色主题
- ✅ 专业排版（用户/助手消息气泡）
- ✅ 项目元数据展示
- ✅ 支持移动端
- ✅ 新增格式: HTML（已有 Markdown / JSON / TXT）

**文件**: `src/ias/interface/conversation_exporter.py`
**测试**: 12 个测试通过

---

#### 5. 因果推理引擎
- ✅ 依赖关系分析（AST 驱动的代码依赖图）
- ✅ 变更影响预测（级联影响分析）
- ✅ 风险等级评估（低 / 中 / 高 / 严重）
- ✅ 测试策略建议
- ✅ 支持循环依赖

**文件**: `src/ias/reasoning/causal_engine.py`
**测试**: 13 个测试通过

---

#### 6. FastAPI REST API
- ✅ POST `/api/generate` - 生成代码项目
- ✅ GET `/api/projects` - 列出所有项目
- ✅ GET `/api/projects/{id}` - 获取项目详情
- ✅ POST `/api/chat` - 对话接口
- ✅ GET `/api/providers` - 列出 LLM providers
- ✅ GET `/api/health` - 健康检查
- ✅ OpenAPI 文档 `/docs` 和 `/redoc`

**文件**: `src/ias/api/main.py`
**测试**: 9 个测试通过

---

#### 7. 工业协议扩展
- ✅ **IEC 61850** - 电力系统通信协议（MMS over TCP）
- ✅ **DNP3** - 分布式网络协议（用于 SCADA 系统）
- 总协议数: 4 个（Modbus RTU / TCP + IEC 61850 + DNP3）

**文件**: `config/protocol.yaml`, `src/ias/knowledge/protocol_center/`
**测试**: 12 个测试通过

---

#### 8. 版本对比器修复
- ✅ 完整实现 `_parse_git_diff()` 方法（之前是 TODO）
- ✅ 支持 unified diff 格式解析
- ✅ 处理新文件 / 删除文件 / 重命名文件 / 二进制文件
- ✅ 解析多文件和每个文件的多个 hunk

**文件**: `src/ias/tools/builtin/version_comparator.py`
**测试**: 20 个测试通过，覆盖率 82.50%

---

### 🔧 改进

#### 测试
- 测试总数: 233 → **345** (+112)
- 测试通过率: **345/345 (100%)**
- 关键模块覆盖率提升: version_comparator 82.50%, causal_engine 82.50%

#### 依赖
- 新增 `fastapi`、`uvicorn`、`python-multipart`（Web 可选依赖）

---

### 📝 文档
- ✅ `README.md` - 更新到 v2.1.0
- ✅ `下一步计划0726.md` - 下一步计划文档
- ✅ `SESSION_SUMMARY_2026-07-25.md` - 会话总结报告

---

### 🐛 Bug 修复
- 修复所有失败测试（345/345 通过）
- Anthropic Provider 属性修复
- 因果引擎依赖图修复
- API 测试导入修复

---

## [2.0.0] - 2026-07-25

### ✨ 新增功能

#### 上下文压缩优化
- ✅ 3 种压缩策略（滑动窗口 / 语义 / 重要性）
- ✅ 智能重要性评分（代码 10x / 错误 8x / 决策 7x）
- ✅ 自动压缩触发（>8000 tokens）
- ✅ 支持 10万+ token 上下文
- ✅ 压缩率 >60%，信息保留率 >95%

**文件**: `src/ias/memory/context_compressor.py` (~500行)

---

#### 多轮推理引擎
- ✅ TaskDecomposer（任务分解器）
- ✅ ExecutionPlanner（执行计划器）
- ✅ DecisionEngine（决策引擎）
- ✅ IterationOptimizer（迭代优化器）

**文件**:
- `src/ias/planner/task_decomposer.py` (~350行)
- `src/ias/planner/execution_planner.py` (~350行)
- `src/ias/planner/decision_engine.py` (~250行)
- `src/ias/planner/iteration_optimizer.py` (~350行)

---

#### 自愈代码系统
- ✅ CodeAnalyzer（AST 静态分析）
- ✅ DiagnosisEngine（错误根因分析）
- ✅ FixExecutor（自动修复 + 回滚）
- ✅ SelfHealingWorkflow（自愈工作流）

**文件**:
- `src/ias/healing/code_analyzer.py` (~300行)
- `src/ias/healing/diagnosis_engine.py` (~300行)
- `src/ias/healing/fix_executor.py` (~300行)
- `src/ias/healing/self_healing_workflow.py` (~300行)

---

#### 插件系统
- ✅ PluginManager（插件加载 / 注册 / 生命周期管理）
- ✅ IASPlugin 基类
- ✅ 3 个示例插件（code_formatter / linter / custom_templates）

**文件**: `src/ias/plugin/plugin_manager.py` (~350行)

---

### 🔧 改进

#### AI 工具集增强
- ✅ EditTool（精确代码编辑）
- ✅ GrepTool（代码搜索）
- ✅ GlobTool（文件匹配）
- ✅ BashTool（命令执行）
- ✅ VersionComparator（完整 git diff 解析）

---

### 📊 性能指标

| 指标 | v1.2.0 | v2.0.0 | 提升 |
|------|--------|--------|------|
| 新增模块 | 0 | 11 | +11 |
| 新增代码 | - | 3,750 行 | - |
| 上下文窗口 | 8K tokens | 100K+ tokens | 12x+ |

---

### 📝 文档
- ✅ `CHANGELOG_v2.0.0.md`
- ✅ `V2.0.0_COMPLETE_REPORT.md`
- ✅ `docs/PLUGIN_SYSTEM.md`
- ✅ `README.md` 更新

---

## [1.2.0] - 2026-07-25

### ✨ 新增功能

#### 对话导出
- ✅ 支持 Markdown / JSON / TXT / HTML 格式
- ✅ 自动包含完整代码

**文件**: `src/ias/interface/conversation_exporter.py` (220行)

---

#### AI 自动提取需求
- ✅ 规则匹配 + LLM 增强
- ✅ 自动识别项目类型 / 功能特性 / 通信协议

**文件**: `src/ias/knowledge/requirement_extractor.py` (340行)

---

#### 版本对比
- ✅ Git 版本对比
- ✅ Unified diff 生成

**文件**: `src/ias/tools/builtin/version_comparator.py` (270行)

---

### 🛡️ 安全增强
- ✅ GUI 输入验证增强
- ✅ Jinja2 变量白名单验证
- ✅ Regex 优化

### 🚀 CI/CD
- ✅ GitHub Actions 配置完成
- ✅ 覆盖率: 72.91%

---

## [1.1.0] - 2026-07-03

### ✨ 新增功能

#### AI 编程工具集
- ✅ EditTool（精确代码编辑）
- ✅ GrepTool（代码搜索）
- ✅ GlobTool（文件匹配）
- ✅ BashTool（命令执行）
- ✅ 增强 FilesystemTool（原子写入 + 备份 + 回滚）

### 🔧 改进
- 移除独立 GeneratorAgent
- 强化路径验证
- 完善权限系统

---

## [1.0.0] - 2026-07-02

### ✨ 新增功能

#### 1. 对话式界面
- 💬 全新的 ChatPanel 组件
- 📜 自动保存对话历史
- 👤 用户消息 / 系统消息区分显示
- ⌨️ Ctrl+Enter 快捷发送

#### 2. 智能迭代修改
- 🔄 自动检测现有项目
- 📝 自动读取现有代码作为上下文
- 🤖 LLM 理解修改意图
- 📊 支持无限次迭代对话

#### 3. 思考过程可视化
- 🧠 实时显示 AI 的思考过程
- 📊 3 阶段进度划分
- ⏳ 时间预估提示
- 📋 详细元数据展示

#### 4. StepFun API 集成
- 🤖 集成 StepFun API
- 🚀 模型：step-3.5-flash-2603
- ⚡ 18 秒平均生成时间
- 📈 16,000+ 字符完整代码生成

#### 5. GUI 开发环境
- 🎨 完整的集成开发环境
- 📁 实时文件树更新
- 👁️ 内置代码查看器
- 📝 详细的执行日志面板

### 🔧 技术改进
- MasterAgent: 3 阶段流程控制
- ArchitectAgent: 需求分析 + 代码生成
- Fallback Chain: stepfun → qwen → openai → ollama → mock

### 🐛 Bug 修复
- 修复 BoardWidget 位置错误
- 修复 MockProvider 模板变量问题
- 修复 StepFun API JSON 模式问题
- 修复超时设置问题

### 📚 文档
- `docs/CHAT_GUIDE.md` - 对话式界面完整指南
- `docs/ITERATION_QUICKREF.md` - 迭代修改快速参考
- `docs/HOW_TO_RUN.md` - 快速开始指南

---

## [0.1.0] - 2026-07-01

### 初始版本

- ✅ 基础的 GUI 界面
- ✅ DeepSeek API 集成
- ✅ 模板化代码生成
- ✅ CLI 模式
- ✅ 基础文档

---

## 版本说明

### 语义化版本

本项目遵循 [Semantic Versioning](https://semver.org/)：

- **主版本号 (Major)**: 不兼容的 API 修改
- **次版本号 (Minor)**: 向下兼容的功能性新增
- **修订号 (Patch)**: 向下兼容的问题修正

### 版本历程

| 版本 | 日期 | 主要特性 |
|------|------|----------|
| **v2.1.0-alpha** | 2026-07-26 | Claude Provider / LLM 缓存 / 因果推理 / Web API / 工业协议 |
| **v2.0.0** | 2026-07-25 | 上下文压缩 / 多轮推理 / 自愈系统 / 插件系统 |
| **v1.2.0** | 2026-07-25 | 对话导出 / AI 需求提取 / 版本对比 |
| **v1.1.0** | 2026-07-03 | Edit/Grep/Glob/Bash 工具集 |
| **v1.0.0** | 2026-07-02 | 对话式界面 / 迭代修改 / GUI |
| **v0.1.0** | 2026-07-01 | 初始版本 |

---

## 下一步计划

### v2.1.0（进行中）

- [x] Claude Provider 支持
- [x] LLM 缓存 + 性能优化
- [x] 错误重试机制
- [x] HTML 对话导出
- [x] 因果推理引擎
- [x] Web API 基础框架
- [x] 工业协议扩展（IEC 61850 / DNP3）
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
- [ ] C++ / Qt 代码生成

---

**查看 [GitHub Releases](https://github.com/xiaowulai-s/AI_Agent/releases) 获取详细发布说明。**
