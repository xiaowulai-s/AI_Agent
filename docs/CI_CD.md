# CI/CD 配置说明

**版本**: v1.2.0
**日期**: 2026-07-25

---

## 概述

本项目的 CI/CD 配置基于 **GitHub Actions**，提供自动化测试、代码检查、构建和发布流程。

---

## 工作流

### 1. CI（持续集成）

**触发条件**:
- 推送到 `main`, `develop`, `feature/**` 分支
- Pull Request 到 `main`, `develop` 分支

**包含任务**:

#### 1.1 Test（测试）
- **多版本测试**: Python 3.10, 3.11, 3.12, 3.13
- **代码质量检查**: ruff, black, mypy
- **单元测试**: pytest 运行所有测试
- **覆盖率报告**: 生成覆盖率报告并上传到 Codecov
- **测试报告**: 上传 HTML 测试报告

#### 1.2 Lint（代码检查）
- Ruff 代码检查
- Black 格式化检查
- Mypy 类型检查

#### 1.3 Security（安全检查）
- 检查硬编码密钥
- 检查依赖漏洞（Safety）

#### 1.4 Build（构建）
- 构建 Python 包
- 检查包完整性
- 上传构建产物

### 2. Release（发布）

**触发条件**:
- 推送版本标签（`v*`）

**包含任务**:
- 发布到 PyPI
- 创建 GitHub Release
- 发布到 GitHub Packages

---

## 本地运行

### 运行完整测试套件

```bash
# 安装测试依赖
pip install -e ".[dev]"

# 运行测试
pytest tests/unit/ -v

# 运行测试 + 覆盖率报告
pytest tests/unit/ --cov=src/ias --cov-report=html

# 查看覆盖率报告
open htmlcov/index.html
```

### 代码质量检查

```bash
# Ruff 检查
ruff check src/ tests/

# Black 格式化
black src/ tests/

# Mypy 类型检查
mypy src/ias/ --ignore-missing-imports
```

### 完整检查（与 CI 一致）

```bash
# 1. 代码质量
ruff check src/ tests/
black --check src/ tests/
mypy src/ias/ --ignore-missing-imports

# 2. 测试
pytest tests/unit/ -v

# 3. 覆盖率
pytest tests/unit/ --cov=src/ias --cov-report=term-missing
```

---

## 配置说明

### pytest.ini_options

在 `pyproject.toml` 中配置：

```toml
[tool.pytest.ini_options]
asyncio_mode = "auto"
testpaths = ["tests"]
pythonpath = ["src"]
addopts = """
    --cov=src/ias
    --cov-report=term-missing
    --cov-report=html
    --cov-report=xml
    --cov-fail-under=70
"""
```

### 覆盖率阈值

- **当前目标**: 70%（v1.2.0）
- **未来目标**: 80%（v1.3.0）
- **长期目标**: 90%（v2.0.0）

### 排除规则

以下文件/目录被排除在覆盖率统计外：
- `*/tests/*` - 测试文件
- `*/__init__.py` - 初始化文件
- `pragma: no cover` - 标记为不覆盖的代码

---

## GitHub Actions 配置

### 文件位置

`.github/workflows/ci.yml`

### 主要环境变量

| 变量 | 说明 | 必需 |
|------|------|------|
| `PYPI_API_TOKEN` | PyPI 发布令牌 | 发布时 |
| `GITHUB_TOKEN` | GitHub Token（自动提供） | 否 |

### 添加 Secrets

1. 打开 GitHub 仓库 → Settings → Secrets and variables → Actions
2. 添加以下 secrets：
   - `PYPI_API_TOKEN`: PyPI API Token

---

## 测试策略

### 测试金字塔

```
       /\
      /  \    集成测试 (少量)
     /    \
    /------\  单元测试 (大量)
```

### 测试类型

1. **单元测试** (`tests/unit/`)
   - 测试单个函数/类
   - 快速执行
   - 覆盖核心逻辑

2. **集成测试** (`tests/integration/`)
   - 测试模块间协作
   - 端到端流程

3. **功能测试** (手动)
   - GUI 功能验证
   - 用户体验测试

### 测试命名规范

- `test_*.py` - 测试文件
- `Test*` - 测试类
- `test_*` - 测试方法

---

## 覆盖率报告

### 查看报告

1. **本地**: `open htmlcov/index.html`
2. **Codecov**: 自动上传到 https://codecov.io

### 覆盖率阈值

- **FAIL**: 覆盖率 < 70%
- **WARNING**: 覆盖率 70-80%
- **SUCCESS**: 覆盖率 ≥ 80%

### 当前覆盖率

```
TOTAL  3957  1072  72.91%
```

**状态**: ✅ 达到 70% 目标

---

## 依赖检查

### pip check

```bash
pip check
```

验证所有依赖是否兼容。

### Safety 检查

```bash
pip install safety
safety check
```

检查已知安全漏洞。

---

## 构建与发布

### 版本管理

遵循语义化版本（SemVer）：

```
v<major>.<minor>.<patch>
```

示例：
- `v1.2.0` - 新功能
- `v1.2.1` - Bug 修复
- `v1.3.0` - 新版本

### 发布流程

1. 更新版本号（`pyproject.toml`）
2. 更新 `CHANGELOG.md`
3. 提交更改
4. 创建 Git tag: `git tag v1.2.0`
5. 推送 tag: `git push origin v1.2.0`
6. GitHub Actions 自动发布

---

## 故障排查

### 测试失败

```bash
# 查看详细错误
pytest tests/unit/test_module.py -v --tb=long

# 运行单个测试
pytest tests/unit/test_module.py::TestClass::test_method -v

# 跳过慢速测试
pytest tests/unit/ -v -m "not slow"
```

### 覆盖率不达标

```bash
# 查看未覆盖的行
coverage report --show-missing

# 生成 HTML 报告
coverage html
open htmlcov/index.html
```

### GitHub Actions 失败

1. 查看 Actions 日志
2. 本地复现：`act` 或 Docker
3. 检查环境变量和 secrets

---

## 最佳实践

### 提交前检查

```bash
# 运行完整检查
ruff check src/ tests/
black --check src/ tests/
mypy src/ias/ --ignore-missing-imports
pytest tests/unit/ --cov=src/ias --cov-fail-under=70
```

### 提交信息格式

```
<type>: <subject>

<body>

<footer>
```

类型：
- `feat`: 新功能
- `fix`: Bug 修复
- `docs`: 文档更新
- `test`: 测试相关
- `refactor`: 重构
- `chore`: 构建/工具

---

**文档维护**: Claude Code
**最后更新**: 2026-07-25
**状态**: ✅ 配置完成
