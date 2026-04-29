"""
errors/error_handler.py  —  Structured error reporting system

Every stage of the compiler can raise a CompilerError.
The ErrorHandler collects them and formats a clean report for the user.
"""

from dataclasses import dataclass, field
from enum import Enum, auto


class ErrorLevel(Enum):
    INFO    = auto()
    WARNING = auto()
    ERROR   = auto()
    FATAL   = auto()


@dataclass
class CompilerError:
    """
    A single diagnostic message from any compiler stage.
    """
    level:   ErrorLevel
    stage:   str          # e.g. "Lexer", "Parser", "Semantic"
    message: str
    hint:    str = ""     # optional fix suggestion

    def __str__(self):
        prefix = {
            ErrorLevel.INFO:    "ℹ INFO",
            ErrorLevel.WARNING: "⚠ WARN",
            ErrorLevel.ERROR:   "✖ ERROR",
            ErrorLevel.FATAL:   "✖ FATAL",
        }[self.level]
        out = f"[{self.stage}] {prefix}: {self.message}"
        if self.hint:
            out += f"\n  Hint: {self.hint}"
        return out


class ErrorHandler:
    """
    Collects and reports CompilerErrors from all pipeline stages.

    Usage:
        eh = ErrorHandler()
        eh.add(CompilerError(ErrorLevel.WARNING, "Parser", "Low confidence"))
        eh.report()
        if eh.has_errors(): ...
    """

    def __init__(self):
        self._errors: list[CompilerError] = []

    def add(self, error: CompilerError):
        self._errors.append(error)

    def add_warning(self, stage: str, message: str, hint: str = ""):
        self._errors.append(
            CompilerError(ErrorLevel.WARNING, stage, message, hint)
        )

    def add_error(self, stage: str, message: str, hint: str = ""):
        self._errors.append(
            CompilerError(ErrorLevel.ERROR, stage, message, hint)
        )

    def has_errors(self) -> bool:
        return any(
            e.level in (ErrorLevel.ERROR, ErrorLevel.FATAL)
            for e in self._errors
        )

    def has_warnings(self) -> bool:
        return any(e.level == ErrorLevel.WARNING for e in self._errors)

    def report(self) -> str:
        if not self._errors:
            return ""
        lines = ["\n── Compiler diagnostics ──────────────────────"]
        for err in self._errors:
            lines.append(str(err))
        lines.append("──────────────────────────────────────────────")
        return "\n".join(lines)

    def clear(self):
        self._errors.clear()

    def all_errors(self) -> list[CompilerError]:
        return list(self._errors)