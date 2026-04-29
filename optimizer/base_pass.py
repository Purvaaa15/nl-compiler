"""
optimizer/base_pass.py — Abstract base class for all optimization passes

Every optimization is a "pass" — it takes a list of TAC instructions
and returns a (possibly shorter/simpler) list.
"""

from abc import ABC, abstractmethod
from ir.tac_instruction import TACInstruction


class BasePass(ABC):
    """
    Interface every optimization pass must implement.

    Usage:
        pass_ = ConstantFolding()
        optimized, count = pass_.run(instructions)
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """Human-readable name of this pass."""
        ...

    @property
    @abstractmethod
    def description(self) -> str:
        """One-line description of what this pass does."""
        ...

    @abstractmethod
    def run(self, instructions: list[TACInstruction]) -> tuple[list[TACInstruction], int]:
        """
        Apply this optimization pass.

        Returns:
            (optimized_instructions, number_of_changes_made)
        """
        ...