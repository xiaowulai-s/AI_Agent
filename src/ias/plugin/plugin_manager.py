"""插件管理器 - 加载、注册和管理插件。

核心能力：
1. 插件加载
2. 插件注册
3. 依赖管理
4. 生命周期管理
"""

from __future__ import annotations

import importlib.util
import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)


@dataclass
class PluginInfo:
    """插件信息。"""

    name: str
    version: str
    description: str
    author: str = ""
    dependencies: list[str] = field(default_factory=list)
    enabled: bool = True

    def to_dict(self) -> dict[str, Any]:
        """转换为字典。"""
        return {
            "name": self.name,
            "version": self.version,
            "description": self.description,
            "author": self.author,
            "dependencies": self.dependencies,
            "enabled": self.enabled,
        }


class IASPlugin:
    """IAS 插件基类。

    所有插件都必须继承此类。

    使用方式：
        class MyPlugin(IASPlugin):
            def on_load(self):
                print("Plugin loaded!")

            def get_tools(self):
                return [MyTool()]
    """

    def on_load(self) -> None:
        """插件加载时调用。"""
        pass

    def on_unload(self) -> None:
        """插件卸载时调用。"""
        pass

    def get_tools(self) -> list[Any]:
        """获取插件提供的工具。

        Returns:
            工具列表
        """
        return []

    def get_templates(self) -> list[Any]:
        """获取插件提供的模板。

        Returns:
            模板列表
        """
        return []

    def on_pre_generation(self, context: dict[str, Any]) -> None:
        """代码生成前的回调。

        Args:
            context: 生成上下文
        """
        pass

    def on_post_generation(self, result: dict[str, Any]) -> None:
        """代码生成后的回调。

        Args:
            result: 生成结果
        """
        pass


class PluginManager:
    """插件管理器。

    加载、注册和管理所有插件。

    使用方式：
        manager = PluginManager()
        manager.load_plugin("my_plugin.py")
        tools = manager.get_all_tools()
    """

    def __init__(self, plugin_dir: str | Path | None = None):
        """初始化插件管理器。

        Args:
            plugin_dir: 插件目录（默认为 ~/.ias/plugins）
        """
        if plugin_dir:
            self.plugin_dir = Path(plugin_dir)
        else:
            self.plugin_dir = Path.home() / ".ias" / "plugins"

        self.plugin_dir.mkdir(parents=True, exist_ok=True)

        self.plugins: dict[str, IASPlugin] = {}
        self.plugin_info: dict[str, PluginInfo] = {}

        logger.info(f"PluginManager 初始化，插件目录: {self.plugin_dir}")

    def load_plugin(self, plugin_path: str | Path) -> bool:
        """加载插件。

        Args:
            plugin_path: 插件文件路径

        Returns:
            是否成功
        """
        plugin_path = Path(plugin_path)

        if not plugin_path.exists():
            logger.error(f"插件文件不存在: {plugin_path}")
            return False

        try:
            # 动态导入模块
            module_name = plugin_path.stem
            spec = importlib.util.spec_from_file_location(module_name, plugin_path)
            if not spec or not spec.loader:
                logger.error(f"无法加载插件: {plugin_path}")
                return False

            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)

            # 查找 IASPlugin 子类
            plugin_class = None
            for name in dir(module):
                obj = getattr(module, name)
                if isinstance(obj, type) and issubclass(obj, IASPlugin) and obj != IASPlugin:
                    plugin_class = obj
                    break

            if not plugin_class:
                logger.error(f"插件中未找到 IASPlugin 子类: {plugin_path}")
                return False

            # 实例化插件
            plugin = plugin_class()
            plugin_name = plugin_class.__name__

            # 注册插件
            self.plugins[plugin_name] = plugin

            # 获取插件信息
            plugin_info = getattr(module, "PLUGIN_INFO", None)
            if plugin_info:
                self.plugin_info[plugin_name] = PluginInfo(
                    name=plugin_info.get("name", plugin_name),
                    version=plugin_info.get("version", "1.0.0"),
                    description=plugin_info.get("description", ""),
                    author=plugin_info.get("author", ""),
                    dependencies=plugin_info.get("dependencies", []),
                )

            # 调用 on_load
            plugin.on_load()

            logger.info(f"插件加载成功: {plugin_name}")
            return True

        except Exception as e:
            logger.error(f"加载插件失败 {plugin_path}: {e}", exc_info=True)
            return False

    def load_all_plugins(self) -> int:
        """加载插件目录中的所有插件。

        Returns:
            成功加载的插件数
        """
        count = 0

        for plugin_file in self.plugin_dir.glob("*.py"):
            if plugin_file.name.startswith("_"):
                continue

            if self.load_plugin(plugin_file):
                count += 1

        logger.info(f"加载完成: {count} 个插件")
        return count

    def unload_plugin(self, plugin_name: str) -> bool:
        """卸载插件。

        Args:
            plugin_name: 插件名称

        Returns:
            是否成功
        """
        if plugin_name not in self.plugins:
            logger.warning(f"插件不存在: {plugin_name}")
            return False

        try:
            plugin = self.plugins[plugin_name]
            plugin.on_unload()

            del self.plugins[plugin_name]
            self.plugin_info.pop(plugin_name, None)

            logger.info(f"插件卸载成功: {plugin_name}")
            return True

        except Exception as e:
            logger.error(f"卸载插件失败 {plugin_name}: {e}")
            return False

    def get_plugin(self, plugin_name: str) -> IASPlugin | None:
        """获取插件。

        Args:
            plugin_name: 插件名称

        Returns:
            插件实例或 None
        """
        return self.plugins.get(plugin_name)

    def get_all_tools(self) -> list[Any]:
        """获取所有插件提供的工具。

        Returns:
            工具列表
        """
        tools = []
        for plugin in self.plugins.values():
            tools.extend(plugin.get_tools())
        return tools

    def get_all_templates(self) -> list[Any]:
        """获取所有插件提供的模板。

        Returns:
            模板列表
        """
        templates = []
        for plugin in self.plugins.values():
            templates.extend(plugin.get_templates())
        return templates

    def list_plugins(self) -> list[PluginInfo]:
        """列出所有插件。

        Returns:
            插件信息列表
        """
        return list(self.plugin_info.values())

    def get_summary(self) -> dict[str, Any]:
        """获取插件摘要。

        Returns:
            摘要信息
        """
        return {
            "total_plugins": len(self.plugins),
            "enabled": sum(1 for p in self.plugin_info.values() if p.enabled),
            "total_tools": len(self.get_all_tools()),
            "total_templates": len(self.get_all_templates()),
            "plugins": [p.to_dict() for p in self.plugin_info.values()],
        }
