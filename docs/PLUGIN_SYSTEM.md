# 插件系统文档

**版本**: v2.0.0
**日期**: 2026-07-25

---

## 📋 概述

IAS 插件系统允许你扩展 IAS 的功能，包括：
- 自定义工具
- 自定义模板
- 自定义分析器
- 自定义工作流

---

## 🚀 快速开始

### 1. 创建插件

在 `plugins/` 目录创建 Python 文件：

```python
from ias.plugin.plugin_manager import IASPlugin

PLUGIN_INFO = {
    "name": "我的插件",
    "version": "1.0.0",
    "description": "插件描述",
    "author": "作者名",
    "dependencies": [],
}

class MyPlugin(IASPlugin):
    def on_load(self):
        print("插件已加载！")

    def get_tools(self):
        return [MyTool()]

    def get_templates(self):
        return [MyTemplate()]
```

### 2. 加载插件

```python
from ias.plugin.plugin_manager import PluginManager

manager = PluginManager()
manager.load_plugin("my_plugin.py")
manager.load_all_plugins()  # 加载所有插件
```

---

## 📚 插件 API

### IASPlugin 基类

所有插件必须继承 `IASPlugin` 类。

#### 生命周期钩子

##### `on_load()`
插件加载时调用。

```python
def on_load(self) -> None:
    """插件加载时调用。"""
    pass
```

##### `on_unload()`
插件卸载时调用。

```python
def on_unload(self) -> None:
    """插件卸载时调用。"""
    pass
```

#### 提供功能

##### `get_tools()`
提供自定义工具。

```python
def get_tools(self) -> list[Any]:
    """返回工具列表。"""
    return [MyTool()]
```

##### `get_templates()`
提供自定义模板。

```python
def get_templates(self) -> list[Any]:
    """返回模板列表。"""
    return [MyTemplate()]
```

#### 钩子函数

##### `on_pre_generation(context)`
代码生成前的回调。

```python
def on_pre_generation(self, context: dict[str, Any]) -> None:
    """代码生成前的回调。"""
    pass
```

##### `on_post_generation(result)`
代码生成后的回调。

```python
def on_post_generation(self, result: dict[str, Any]) -> None:
    """代码生成后的回调。"""
    pass
```

---

## 🔧 PluginManager

### 初始化

```python
from pathlib import Path
from ias.plugin.plugin_manager import PluginManager

# 使用默认目录 (~/.ias/plugins)
manager = PluginManager()

# 指定插件目录
manager = PluginManager(plugin_dir=Path("./my_plugins"))
```

### 加载插件

```python
# 加载单个插件
success = manager.load_plugin("my_plugin.py")

# 加载所有插件
count = manager.load_all_plugins()
```

### 卸载插件

```python
# 卸载指定插件
success = manager.unload_plugin("MyPlugin")

# 获取插件
plugin = manager.get_plugin("MyPlugin")
```

### 获取功能

```python
# 获取所有工具
tools = manager.get_all_tools()

# 获取所有模板
templates = manager.get_all_templates()

# 列出插件
plugins = manager.list_plugins()

# 获取摘要
summary = manager.get_summary()
```

---

## 📁 插件目录结构

```
plugins/
├── my_plugin_1.py
├── my_plugin_2/
│   ├── __init__.py
│   ├── plugin.py
│   └── tools.py
└── my_plugin_3.py
```

插件可以是单个 Python 文件或包含 `__init__.py` 的目录。

---

## 💡 示例插件

### 示例 1：代码格式化插件

```python
from ias.plugin.plugin_manager import IASPlugin

PLUGIN_INFO = {
    "name": "代码格式化插件",
    "version": "1.0.0",
    "description": "提供代码格式化功能",
}

class CodeFormatterPlugin(IASPlugin):
    def get_tools(self):
        return [CodeFormatterTool()]

class CodeFormatterTool:
    def format(self, code: str, language: str = "python") -> str:
        if language == "python":
            import black
            mode = black.Mode()
            return black.format_str(code, mode=mode)
        return code
```

### 示例 2：自定义模板插件

```python
from ias.plugin.plugin_manager import IASPlugin

PLUGIN_INFO = {
    "name": "FastAPI 模板插件",
    "version": "1.0.0",
    "description": "提供 FastAPI 项目模板",
}

class FastAPITemplatePlugin(IASPlugin):
    def get_templates(self):
        return [
            {
                "id": "fastapi_crud",
                "name": "FastAPI CRUD",
                "description": "FastAPI CRUD 模板",
                "template": "template_content",
            }
        ]
```

### 示例 3：自定义分析器插件

```python
from ias.plugin.plugin_manager import IASPlugin

PLUGIN_INFO = {
    "name": "安全检查插件",
    "version": "1.0.0",
    "description": "提供额外的安全检查",
}

class SecurityPlugin(IASPlugin):
    def on_pre_generation(self, context: dict) -> None:
        # 生成前的安全检查
        pass

    def on_post_generation(self, result: dict) -> None:
        # 生成后的安全检查
        pass
```

---

## 🔒 插件安全

### 安全建议

1. **仅加载受信任的插件**
   - 插件可以执行任意 Python 代码
   - 只加载来自可信来源的插件

2. **审查插件代码**
   - 在加载前检查插件代码
   - 注意敏感操作（文件系统、网络请求等）

3. **使用沙箱（未来）**
   - 计划在 v2.1.0 添加插件沙箱

### 权限

插件继承 IAS 的所有权限：
- 文件读写
- 网络访问
- 系统命令

---

## 🐛 调试

### 启用调试日志

```python
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger("ias.plugin")
```

### 常见问题

#### 插件加载失败

检查：
1. 插件是否继承 `IASPlugin`
2. 是否存在 `PLUGIN_INFO` 字典
3. 是否有语法错误

#### 工具不生效

确保：
1. `get_tools()` 返回工具列表
2. 工具已注册到 ToolManager

---

## 📖 API 参考

### PluginInfo

插件信息数据类。

| 字段 | 类型 | 说明 |
|------|------|------|
| name | str | 插件名称 |
| version | str | 版本号 |
| description | str | 描述 |
| author | str | 作者 |
| dependencies | list | 依赖列表 |
| enabled | bool | 是否启用 |

### IASPlugin

插件基类。

| 方法 | 说明 |
|------|------|
| on_load() | 加载时调用 |
| on_unload() | 卸载时调用 |
| get_tools() | 获取工具 |
| get_templates() | 获取模板 |
| on_pre_generation() | 生成前回调 |
| on_post_generation() | 生成后回调 |

### PluginManager

插件管理器。

| 方法 | 说明 |
|------|------|
| load_plugin(path) | 加载单个插件 |
| load_all_plugins() | 加载所有插件 |
| unload_plugin(name) | 卸载插件 |
| get_plugin(name) | 获取插件 |
| get_all_tools() | 获取所有工具 |
| get_all_templates() | 获取所有模板 |
| list_plugins() | 列出插件 |
| get_summary() | 获取摘要 |

---

## 🎯 最佳实践

1. **插件命名规范**
   - 使用有意义的名称
   - 避免与现有插件冲突

2. **文档**
   - 提供清晰的文档
   - 包含使用示例

3. **错误处理**
   - 捕获并记录异常
   - 不要破坏主流程

4. **版本管理**
   - 遵循语义化版本
   - 记录变更日志

---

**文档维护**: Claude Code
**最后更新**: 2026-07-25
**版本**: v2.0.0
