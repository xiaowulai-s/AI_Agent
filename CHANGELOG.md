# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-07-02

### ✨ 新增功能

#### 1. 对话式界面
- 💬 全新的 ChatPanel 组件，支持对话式需求输入
- 📜 自动保存对话历史
- 👤 用户消息（蓝色，右对齐）和系统消息（灰色，左对齐）区分显示
- ⌨️ Ctrl+Enter 快捷发送
- 🗑️ 一键清空对话

#### 2. 智能迭代修改
- 🔄 自动检测现有项目
- 📝 自动读取现有代码作为上下文
- 🤖 LLM 理解修改意图，保留所有现有功能
- 📊 支持无限次迭代对话

#### 3. 思考过程可视化
- 🧠 实时显示 AI 的思考过程
- 📊 清晰的 3 阶段进度划分（需求分析 → 代码生成 → 文件写入）
- ⏳ 时间预估提示
- 📋 详细的元数据展示（项目名称、代码大小、文件列表等）

#### 4. StepFun API 集成
- 🤖 集成 StepFun API（阶跃星辰）
- 🚀 模型：step-3.5-flash-2603
- ⚡ 18 秒平均生成时间
- 📈 16,000+ 字符完整代码生成

#### 5. GUI 开发环境
- 🎨 完整的集成开发环境
- 📁 实时文件树更新
- 👁️ 内置代码查看器
- 📝 详细的执行日志面板
- 🔄 Tab 切换支持多个工作区
- ⚙️ Provider 可视化配置

### 🔧 技术改进

#### Agent 层
- **MasterAgent**: 3 阶段流程控制
- **ArchitectAgent**: 需求分析 + 完整代码生成
- **GeneratorAgent**: LLM 代码优先 + 模板回退策略

#### Prompt 优化
- **architect_code**: 支持场景判断（全新开发 vs 迭代修改）
- 明确区分 "[现有代码修改请求]" 和 "[修改要求]"

#### Provider 层
- **StepFunProvider**: 自定义 URL builder，移除 response_format 参数
- **Timeout 优化**: 180 秒超时设置
- **Fallback Chain**: stepfun → qwen → openai → ollama → mock

#### GUI 层
- **ChatPanel**: 独立的对话面板组件
- **日志解析器**: 智能解析后台日志并更新对话面板
- **迭代检测**: 自动识别新项目/修改项目

### 🐛 Bug 修复

- **修复**: BoardWidget 位置错误导致所有项目包含五子棋代码
- **修复**: MockProvider 返回模板变量 `{{ app_title }}` 的问题
- **修复**: StepFun API JSON 模式返回空对象的问题
- **修复**: 超时设置过短导致生成失败
- **修复**: GUI 模型信息显示 "unknown / unknown" 的问题
- **修复**: 批处理脚本中文编码问题

### 📚 文档

#### 新增文档
- `docs/CHAT_GUIDE.md` - 对话式界面完整指南
- `docs/ITERATION_QUICKREF.md` - 迭代修改快速参考
- `docs/ITERATION_FEATURE.md` - 迭代修改详解
- `docs/LOG_ENHANCEMENT.md` - 日志增强详解
- `docs/FEATURE_COMPLETE.md` - 完整功能列表
- `docs/HOW_TO_RUN.md` - 快速开始指南
- `docs/OFFLINE_VS_ONLINE.md` - 离线/在线模式对比

#### 更新文档
- `README.md` - 完全重写，包含完整的项目介绍
- `pyproject.toml` - 更新版本号和描述

### 🗂️ 项目整理

- 创建 `docs/` 目录存放所有文档
- 清理根目录，只保留核心文件
- 统一文档格式和结构
- 更新版本号：0.1.0 → 1.0.0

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

- **v0.1.0**: 初始版本，基础功能
- **v1.0.0**: 重大更新，对话式界面 + 迭代修改 + 思考过程可视化

---

## 下一步计划

### v1.1.0（计划中）

- [ ] AI 自动提取需求
- [ ] 需求模板库
- [ ] 版本对比功能
- [ ] 对话导出功能

### v1.2.0（计划中）

- [ ] 主题切换（深色/浅色）
- [ ] 代码高亮优化
- [ ] 项目模板市场
- [ ] 协作功能

### v2.0.0（远期）

- [ ] Web 界面
- [ ] REST API
- [ ] 插件系统
- [ ] 云部署支持

---

**查看 [GitHub Releases](https://github.com/xiaowulai-s/AI_Agent/releases) 获取详细发布说明。**
