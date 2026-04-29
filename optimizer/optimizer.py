"""
optimizer/optimizer.py — Master optimizer

Runs all optimization passes in sequence and reports results.
Passes run in order: Constant Folding → Strength Reduction → DCE
"""

from ir.tac_instruction import TACInstruction
from .constant_folding    import ConstantFolding
from .strength_reduction  import StrengthReduction
from .dead_code           import DeadCodeElimination
from .base_pass           import BasePass


class OptimizationResult:
    """Holds before/after stats for the full optimization run."""

    def __init__(self):
        self.passes:         list[dict] = []
        self.original_count: int = 0
        self.final_count:    int = 0

    def add_pass(self, name: str, description: str,
                 before: int, after: int, changes: int):
        self.passes.append({
            "name":        name,
            "description": description,
            "before":      before,
            "after":       after,
            "changes":     changes,
            "reduction":   before - after,
        })

    @property
    def total_reduction(self) -> int:
        return self.original_count - self.final_count

    @property
    def reduction_pct(self) -> float:
        if self.original_count == 0:
            return 0.0
        return round((self.total_reduction / self.original_count) * 100, 1)

    def report(self) -> str:
        lines = [
            "─" * 54,
            "  OPTIMIZER REPORT",
            "─" * 54,
            f"  {'Pass':<25} {'Before':>6} {'After':>6} {'Saved':>6}",
            f"  {'─'*25} {'─'*6} {'─'*6} {'─'*6}",
        ]
        for p in self.passes:
            lines.append(
                f"  {p['name']:<25} {p['before']:>6} "
                f"{p['after']:>6} {p['reduction']:>6}"
            )
        lines += [
            f"  {'─'*25} {'─'*6} {'─'*6} {'─'*6}",
            f"  {'TOTAL':<25} {self.original_count:>6} "
            f"{self.final_count:>6} {self.total_reduction:>6}",
            f"  Reduction: {self.reduction_pct}%",
            "─" * 54,
        ]
        return "\n".join(lines)


class Optimizer:
    """
    Runs all optimization passes in sequence.

    Order matters:
      1. Constant Folding    — simplify constants first
      2. Strength Reduction  — replace expensive ops
      3. Dead Code Elim.     — clean up now-unused temps
    """

    def __init__(self):
        self._passes: list[BasePass] = [
            ConstantFolding(),
            StrengthReduction(),
            DeadCodeElimination(),
        ]

    def optimize(
        self,
        instructions: list[TACInstruction]
    ) -> tuple[list[TACInstruction], OptimizationResult]:
        """
        Run all passes. Returns optimized instructions + full report.
        """
        result = OptimizationResult()
        result.original_count = len(instructions)

        current = instructions

        for pass_ in self._passes:
            before           = len(current)
            current, changes = pass_.run(current)
            after            = len(current)

            result.add_pass(
                name        = pass_.name,
                description = pass_.description,
                before      = before,
                after       = after,
                changes     = changes,
            )

        result.final_count = len(current)
        return current, result