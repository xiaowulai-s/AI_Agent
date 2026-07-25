"""符号索引系统 —— AST 解析与代码理解。

核心能力：
1. Python AST 解析
2. 符号索引（函数/类/变量/导入）
3. 调用关系图
4. 依赖分析
"""

from __future__ import annotations

import ast
import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)


@dataclass
class Symbol:
    """符号定义。"""
    name: str
    type: str  # "function" | "class" | "variable" | "import"
    file_path: str
    line: int
    column: int = 0
    docstring: str | None = None
    parent: str | None = None  # 父类或模块
    children: list[str] = field(default_factory=list)  # 子函数/方法
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class CallGraph:
    """调用关系。"""
    caller: str  # 调用者
    callee: str  # 被调用者
    file_path: str
    line: int


class SymbolIndexer:
    """符号索引器。

    扫描 Python 文件，提取符号定义和调用关系。
    """

    def __init__(self, workspace_root: str | Path):
        self._root = Path(workspace_root).resolve()
        self._symbols: dict[str, Symbol] = {}  # name -> Symbol
        self._calls: list[CallGraph] = []
        self._files: list[str] = []

    def index_file(self, file_path: str | Path) -> list[Symbol]:
        """索引单个文件。

        Args:
            file_path: 文件路径

        Returns:
            该文件的符号列表
        """
        file_path = Path(file_path)
        if not file_path.is_absolute():
            file_path = self._root / file_path

        try:
            content = file_path.read_text(encoding="utf-8")
            tree = ast.parse(content)
        except Exception as e:
            logger.warning("Failed to parse %s: %s", file_path, e)
            return []

        rel_path = str(file_path.relative_to(self._root))
        symbols = []
        current_class = None

        class Visitor(ast.NodeVisitor):
            def __init__(self, indexer: SymbolIndexer):
                self.indexer = indexer
                self.current_class = None

            def visit_ClassDef(self, node: ast.ClassDef):
                # 类定义
                symbol = Symbol(
                    name=node.name,
                    type="class",
                    file_path=rel_path,
                    line=node.lineno,
                    column=node.col_offset,
                    docstring=ast.get_docstring(node),
                )
                self.indexer._symbols[node.name] = symbol
                symbols.append(symbol)

                # 进入类
                old_class = self.current_class
                self.current_class = node.name
                self.generic_visit(node)
                self.current_class = old_class

            def visit_FunctionDef(self, node: ast.FunctionDef):
                # 函数/方法定义
                parent = self.current_class if self.current_class else None
                symbol = Symbol(
                    name=node.name,
                    type="function",
                    file_path=rel_path,
                    line=node.lineno,
                    column=node.col_offset,
                    docstring=ast.get_docstring(node),
                    parent=parent,
                )

                # 添加到索引
                full_name = f"{parent}.{node.name}" if parent else node.name
                self.indexer._symbols[full_name] = symbol
                symbols.append(symbol)

                # 更新父类的 children
                if parent and parent in self.indexer._symbols:
                    self.indexer._symbols[parent].children.append(node.name)

                # 分析函数体内的调用
                self._analyze_calls(node, rel_path, full_name)

                self.generic_visit(node)

            def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef):
                # 异步函数
                self.visit_FunctionDef(node)

            def visit_Import(self, node: ast.Import):
                for alias in node.names:
                    name = alias.asname or alias.name
                    symbol = Symbol(
                        name=name,
                        type="import",
                        file_path=rel_path,
                        line=node.lineno,
                        metadata={"imported": alias.name},
                    )
                    self.indexer._symbols[name] = symbol
                    symbols.append(symbol)

            def visit_ImportFrom(self, node: ast.ImportFrom):
                module = node.module or ""
                for alias in node.names:
                    name = alias.asname or alias.name
                    symbol = Symbol(
                        name=name,
                        type="import",
                        file_path=rel_path,
                        line=node.lineno,
                        metadata={"imported": f"{module}.{alias.name}"},
                    )
                    self.indexer._symbols[name] = symbol
                    symbols.append(symbol)

            def _analyze_calls(self, node: ast.FunctionDef, file_path: str, caller: str):
                """分析函数调用。"""
                for child in ast.walk(node):
                    if isinstance(child, ast.Call):
                        # 简单处理：只处理 Name 调用（a.b.c 暂不处理）
                        if isinstance(child.func, ast.Name):
                            callee = child.func.id
                            self.indexer._calls.append(CallGraph(
                                caller=caller,
                                callee=callee,
                                file_path=file_path,
                                line=child.lineno,
                            ))

        visitor = Visitor(self)
        visitor.visit(tree)

        if rel_path not in self._files:
            self._files.append(rel_path)

        logger.info("Indexed %s: %d symbols", rel_path, len(symbols))
        return symbols

    def index_directory(self, pattern: str = "**/*.py") -> dict[str, list[Symbol]]:
        """索引目录。

        Args:
            pattern: 文件匹配模式

        Returns:
            {file_path: [Symbol]}
        """
        results = {}
        for file_path in self._root.rglob("*.py"):
            if file_path.is_file():
                symbols = self.index_file(file_path)
                if symbols:
                    results[str(file_path.relative_to(self._root))] = symbols

        logger.info("Indexed %d files, %d symbols, %d calls",
                   len(self._files), len(self._symbols), len(self._calls))
        return results

    def find_symbol(self, name: str) -> Symbol | None:
        """查找符号。

        Args:
            name: 符号名

        Returns:
            Symbol 或 None
        """
        return self._symbols.get(name)

    def find_symbols_in_file(self, file_path: str) -> list[Symbol]:
        """查找文件中的所有符号。

        Args:
            file_path: 文件路径

        Returns:
            符号列表
        """
        return [s for s in self._symbols.values() if s.file_path == file_path]

    def find_references(self, name: str) -> list[Symbol]:
        """查找符号引用。

        Args:
            name: 符号名

        Returns:
            引用该符号的位置列表
        """
        # 简单实现：查找所有调用关系
        references = []
        for call in self._calls:
            if call.callee == name:
                # 找到调用者
                caller_sym = self._symbols.get(call.caller)
                if caller_sym:
                    references.append(caller_sym)
        return references

    def get_call_graph(self, function_name: str) -> dict[str, Any]:
        """获取函数的调用图。

        Args:
            function_name: 函数名

        Returns:
            {
                "function": Symbol,
                "calls": [Symbol],  # 调用的函数
                "called_by": [Symbol],  # 被谁调用
            }
        """
        func_sym = self._symbols.get(function_name)
        if not func_sym:
            return {}

        # 该函数调用的函数
        calls = []
        for call in self._calls:
            if call.caller == function_name:
                callee_sym = self._symbols.get(call.callee)
                if callee_sym:
                    calls.append(callee_sym)

        # 调用该函数的函数
        called_by = []
        for call in self._calls:
            if call.callee == function_name:
                caller_sym = self._symbols.get(call.caller)
                if caller_sym:
                    called_by.append(caller_sym)

        return {
            "function": func_sym,
            "calls": calls,
            "called_by": called_by,
        }

    def get_dependencies(self, file_path: str) -> list[str]:
        """获取文件的依赖。

        Args:
            file_path: 文件路径

        Returns:
            依赖的文件列表
        """
        imports = []
        for symbol in self._symbols.values():
            if symbol.file_path == file_path and symbol.type == "import":
                imports.append(symbol.metadata.get("imported", symbol.name))
        return imports

    def get_statistics(self) -> dict[str, Any]:
        """获取统计信息。"""
        type_counts = {}
        for symbol in self._symbols.values():
            type_counts[symbol.type] = type_counts.get(symbol.type, 0) + 1

        return {
            "files": len(self._files),
            "symbols": len(self._symbols),
            "calls": len(self._calls),
            "by_type": type_counts,
        }

    def clear(self):
        """清空索引。"""
        self._symbols.clear()
        self._calls.clear()
        self._files.clear()
