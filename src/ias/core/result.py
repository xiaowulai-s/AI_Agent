"""Result[T] —— 统一的错误传递类型。

显式区分成功与失败，避免异常控制流在 Agent 间传播，便于编排层聚合。
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Generic, TypeVar

T = TypeVar("T")


@dataclass(frozen=True, slots=True)
class Ok(Generic[T]):
    value: T

    @property
    def ok(self) -> bool:
        return True

    @property
    def error(self) -> None:
        return None


@dataclass(frozen=True, slots=True)
class Err:
    message: str
    code: str = "E_GENERIC"

    @property
    def ok(self) -> bool:
        return False

    @property
    def value(self) -> None:
        return None


Result = Ok[T] | Err
