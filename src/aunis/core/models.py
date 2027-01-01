"""Core data models used by every Aunis frontend."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Callable

@dataclass(frozen=True)
class ArgumentSpec:
    """Description of one command argument."""
    name: str
    converter: Callable[[Any], Any]
    user: bool = True
    default: Any = None

@dataclass(frozen=True)
class CommandSpec:
    """Complete description of a registered command."""
    name: str
    function: Callable[..., Any]
    arguments: tuple[ArgumentSpec, ...] = ()
    target: str = "function"

@dataclass(frozen=True)
class CommandCall:
    """A fully prepared command ready for execution."""
    name: str
    arguments: tuple[Any, ...] = ()

@dataclass(frozen=True)
class CommandResult:
    """Normalized result returned by any Aunis command."""
    command: str
    response: Any = ""
    values: tuple[Any, ...] = ()

    @property
    def value(self) -> Any:
        """Return the only value directly, otherwise return all values."""
        if len(self.values) == 1:
            return self.values[0]
        return self.values


__all__ = ['ArgumentSpec', 'CommandSpec', 'CommandCall', 'CommandResult']
