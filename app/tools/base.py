"""
app/tools/base.py
Base class and result type for all tool implementations.
"""
from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass
class ToolResult:
    tool_name: str
    success: bool
    summary: str           # Human-readable text injected into the LLM prompt
    raw_data: Any = None   # Raw API response (optional, for debugging)
    error: str = ""


class BaseTool(ABC):
    name: str = "base_tool"

    @abstractmethod
    def should_run(self, query: str) -> bool:
        """Return True if this tool is relevant to the query."""
        ...

    @abstractmethod
    def run(self, query: str) -> ToolResult:
        """Execute the tool and return a ToolResult."""
        ...
