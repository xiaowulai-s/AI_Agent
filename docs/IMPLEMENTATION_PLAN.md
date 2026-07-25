# IAS 改进实施计划

**目标**: 移除独立生成器，补齐 Claude Code 核心能力
**日期**: 2026-07-03
**优先级**: P0 (立即执行)

---

## 📋 实施清单

### Phase 1: 移除 GeneratorAgent (P0)

- [x] 1. 分析 GeneratorAgent 依赖
- [ ] 2. 将 GeneratorAgent 逻辑集成到 MasterAgent
- [ ] 3. 更新 `config/agent.yaml`
- [ ] 4. 删除 `generator_agent.py`
- [ ] 5. 更新测试
- [ ] 6. 验证功能

### Phase 2: 实现 EditTool (P0)

- [ ] 1. 创建 `EditTool` 类
- [ ] 2. 实现精确字符串替换
- [ ] 3. 实现多文件编辑
- [ ] 4. 添加原子备份机制
- [ ] 5. 注册到 ToolManager
- [ ] 6. 更新权限配置
- [ ] 7. 编写测试

### Phase 3: 实现 GrepTool (P0)

- [ ] 1. 创建 `GrepTool` 类
- [ ] 2. 实现正则表达式搜索
- [ ] 3. 实现文件 Glob 匹配
- [ ] 4. 添加结果格式化
- [ ] 5. 注册到 ToolManager
- [ ] 6. 编写测试

### Phase 4: 实现 BashTool (P1)

- [ ] 1. 创建 `BashTool` 类
- [ ] 2. 实现命令执行（带超时）
- [ ] 3. 实现安全限制（黑名单）
- [ ] 4. 注册到 ToolManager
- [ ] 5. 更新权限配置
- [ ] 6. 编写测试

### Phase 5: 增强文件系统工具 (P1)

- [ ] 1. 实现原子写入
- [ ] 2. 添加备份机制
- [ ] 3. 强化路径验证
- [ ] 4. 添加符号链接检查

### Phase 6: 对话持久化 (P1)

- [ ] 1. 设计对话存储 schema
- [ ] 2. 实现 SQLite 存储
- [ ] 3. 实现会话管理
- [ ] 4. 更新 GUI 支持多会话

---

## 🔧 实施细节

### 2.1 EditTool 设计

```python
class EditTool(Tool):
    name = "edit"
    description = "精确编辑文件内容（替换指定文本）"

    parameters = {
        "path": "文件路径（相对于 workspace）",
        "old_string": "要替换的原文（必须完全匹配）",
        "new_string": "新内容",
        "replace_all": "是否替换所有匹配（默认 false）"
    }

    async def execute(self, path: str, old_string: str, new_string: str, replace_all: bool = False):
        # 1. 读取文件
        # 2. 验证 old_string 存在且唯一（除非 replace_all）
        # 3. 备份原文件
        # 4. 执行替换
        # 5. 写入新文件
        # 6. 返回 diff 结果
```

### 2.2 GrepTool 设计

```python
class GrepTool(Tool):
    name = "grep"
    description = "在文件中搜索正则表达式"

    parameters = {
        "pattern": "正则表达式模式",
        "path": "搜索路径（默认 workspace）",
        "glob": "文件匹配模式（如 *.py）",
        "output_mode": "输出模式：content/files/count"
    }

    async def execute(self, pattern: str, path: str = ".", glob: str = None, output_mode: str = "content"):
        # 1. 遍历文件
        # 2. 应用正则匹配
        # 3. 格式化输出
        # 4. 返回结果
```

### 2.3 BashTool 设计

```python
class BashTool(Tool):
    name = "bash"
    description = "执行 Shell 命令（受限制）"

    parameters = {
        "command": "要执行的命令",
        "timeout": "超时时间（秒，默认 60）",
        "cwd": "工作目录（默认 workspace）"
    }

    # 黑名单命令
    BLACKLIST = ["rm -rf /", "del /f /s /q C:\\", "format", "dd", "mkfs"]

    async def execute(self, command: str, timeout: int = 60, cwd: str = "."):
        # 1. 检查黑名单
        # 2. 执行命令（超时控制）
        # 3. 捕获 stdout/stderr
        # 4. 返回结果
```

---

## 📊 成功指标

### Phase 1 (GeneratorAgent 移除)

- ✅ MasterAgent 测试通过率 100%
- ✅ 生成项目功能正常
- ✅ 代码行数减少 > 10%
- ✅ 无回归问题

### Phase 2-3 (Edit + Grep)

- ✅ EditTool 精确替换测试通过
- ✅ 原子备份验证通过
- ✅ GrepTool 搜索准确率 100%
- ✅ 多文件编辑功能正常

### Phase 4 (Bash)

- ✅ 基础命令执行正常
- ✅ 黑名单拦截有效
- ✅ 超时控制正常

---

## ⚠️ 风险评估

| 风险 | 可能性 | 影响 | 缓解措施 |
|------|--------|------|----------|
| **GeneratorAgent 移除导致功能失效** | 中 | 高 | 充分测试 + 渐进式重构 |
| **EditTool 替换逻辑错误** | 低 | 高 | 备份机制 + 单元测试 |
| **BashTool 安全问题** | 中 | 高 | 黑名单 + 权限控制 |
| **性能下降** | 低 | 中 | 性能测试 + 优化 |

---

## 📝 测试策略

### 单元测试

- ✅ EditTool 测试（字符串替换、多文件、失败场景）
- ✅ GrepTool 测试（正则、glob、结果）
- ✅ BashTool 测试（命令执行、超时、黑名单）
- ✅ MasterAgent 集成测试

### 集成测试

- ✅ 端到端流程：需求 → 生成 → 编辑 → 测试
- ✅ 权限验证
- ✅ 错误处理

### 性能测试

- ✅ 大文件编辑性能
- ✅ 大量文件搜索性能
- ✅ 并发操作稳定性

---

## 🎯 验收标准

### Phase 1

- [ ] `config/agent.yaml` 中无 generator 配置
- [ ] `generator_agent.py` 已删除
- [ ] MasterAgent 测试通过
- [ ] GUI 生成项目功能正常

### Phase 2

- [ ] EditTool 可精确替换文件内容
- [ ] 自动备份原文件
- [ ] 替换失败时回滚
- [ ] 支持多文件批量编辑

### Phase 3

- [ ] GrepTool 可搜索文件内容
- [ ] GlobTool 可匹配文件
- [ ] 支持正则表达式
- [ ] 结果格式化输出

### Phase 4

- [ ] BashTool 可执行命令
- [ ] 黑名单命令被拦截
- [ ] 超时控制正常
- [ ] 输出捕获完整

---

## 📅 时间估算

| Phase | 工作量 | 时间估算 |
|-------|--------|----------|
| Phase 1 | 移除 GeneratorAgent | 2-3 小时 |
| Phase 2 | EditTool | 4-6 小时 |
| Phase 3 | GrepTool | 3-4 小时 |
| Phase 4 | BashTool | 3-4 小时 |
| Phase 5 | 文件系统增强 | 2-3 小时 |
| **总计** | | **14-20 小时** |

---

**下一步**: 开始 Phase 1 实施
