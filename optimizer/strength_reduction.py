"""
optimizer/strength_reduction.py — Strength Reduction pass

Replaces expensive operations with cheaper equivalents.

Examples:
    x ** 2   →  x * x          (power → multiply)
    x ** 1   →  x              (power → identity)
    x * 1    →  x              (multiply by 1)
    x * 0    →  0              (multiply by 0)
    x + 0    →  x              (add 0)
    x - 0    →  x              (subtract 0)
    x / 1    →  x              (divide by 1)
"""

import re
from ir.tac_instruction import TACInstruction, TACOp
from .base_pass import BasePass


def _is_const(s: str, value: float) -> bool:
    """Check if string s represents the given constant value."""
    try:
        return float(s) == value
    except (ValueError, TypeError):
        return False


class StrengthReduction(BasePass):

    @property
    def name(self) -> str:
        return "Strength Reduction"

    @property
    def description(self) -> str:
        return "Replaces expensive operations with cheaper equivalents"

    def run(self, instructions: list[TACInstruction]) -> tuple[list[TACInstruction], int]:
        optimized = []
        changes   = 0

        for instr in instructions:
            reduced, new_instr = self._try_reduce(instr)
            optimized.append(new_instr)
            if reduced:
                changes += 1

        # Also scan ASSIGN expressions for patterns like "x ** 2"
        final   = []
        changes2 = 0
        for instr in optimized:
            reduced, new_instr = self._reduce_expr_string(instr)
            final.append(new_instr)
            if reduced:
                changes2 += 1

        return final, changes + changes2

    def _try_reduce(self, instr: TACInstruction) -> tuple[bool, TACInstruction]:
        """Apply strength reduction to a single TAC instruction."""

        op  = instr.op
        op1 = instr.op1 or ""
        op2 = instr.op2 or ""

        # ── x ** 2  →  x * x ──────────────────────────────────────────
        if op == TACOp.POW and _is_const(op2, 2):
            return True, TACInstruction(
                op      = TACOp.MUL,
                result  = instr.result,
                op1     = op1,
                op2     = op1,
                comment = f"strength: {op1}**2 → {op1}*{op1}"
            )

        # ── x ** 1  →  x ──────────────────────────────────────────────
        if op == TACOp.POW and _is_const(op2, 1):
            return True, TACInstruction(
                op      = TACOp.ASSIGN,
                result  = instr.result,
                op1     = op1,
                comment = f"strength: {op1}**1 → {op1}"
            )

        # ── x ** 0  →  1 ──────────────────────────────────────────────
        if op == TACOp.POW and _is_const(op2, 0):
            return True, TACInstruction(
                op      = TACOp.ASSIGN,
                result  = instr.result,
                op1     = "1",
                comment = f"strength: {op1}**0 → 1"
            )

        # ── x * 1  →  x ───────────────────────────────────────────────
        if op == TACOp.MUL and (_is_const(op2, 1) or _is_const(op1, 1)):
            keep = op1 if _is_const(op2, 1) else op2
            return True, TACInstruction(
                op      = TACOp.ASSIGN,
                result  = instr.result,
                op1     = keep,
                comment = f"strength: x*1 → x"
            )

        # ── x * 0  →  0 ───────────────────────────────────────────────
        if op == TACOp.MUL and (_is_const(op2, 0) or _is_const(op1, 0)):
            return True, TACInstruction(
                op      = TACOp.ASSIGN,
                result  = instr.result,
                op1     = "0",
                comment = f"strength: x*0 → 0"
            )

        # ── x + 0  →  x ───────────────────────────────────────────────
        if op == TACOp.ADD and (_is_const(op2, 0) or _is_const(op1, 0)):
            keep = op1 if _is_const(op2, 0) else op2
            return True, TACInstruction(
                op      = TACOp.ASSIGN,
                result  = instr.result,
                op1     = keep,
                comment = f"strength: x+0 → x"
            )

        # ── x - 0  →  x ───────────────────────────────────────────────
        if op == TACOp.SUB and _is_const(op2, 0):
            return True, TACInstruction(
                op      = TACOp.ASSIGN,
                result  = instr.result,
                op1     = op1,
                comment = f"strength: x-0 → x"
            )

        # ── x / 1  →  x ───────────────────────────────────────────────
        if op == TACOp.DIV and _is_const(op2, 1):
            return True, TACInstruction(
                op      = TACOp.ASSIGN,
                result  = instr.result,
                op1     = op1,
                comment = f"strength: x/1 → x"
            )

        return False, instr

    def _reduce_expr_string(self, instr: TACInstruction) -> tuple[bool, TACInstruction]:
        """
        Catch patterns inside expression strings like 'x ** 2' or 'n * 1'
        that come from ASSIGN nodes with complex op1 strings.
        """
        if instr.op != TACOp.ASSIGN or not instr.op1:
            return False, instr

        expr = instr.op1
        original = expr

        # x ** 2 → x * x
        m = re.match(r'^(\w+)\s*\*\*\s*2$', expr.strip())
        if m:
            x = m.group(1)
            return True, TACInstruction(
                op      = TACOp.ASSIGN,
                result  = instr.result,
                op1     = f"{x} * {x}",
                comment = f"strength: {x}**2 → {x}*{x}"
            )

        # x ** 1 → x
        m = re.match(r'^(\w+)\s*\*\*\s*1$', expr.strip())
        if m:
            return True, TACInstruction(
                op      = TACOp.ASSIGN,
                result  = instr.result,
                op1     = m.group(1),
                comment = f"strength: **1 → identity"
            )

        # x * 1 → x  or  1 * x → x
        m = re.match(r'^(\w+)\s*\*\s*1$|^1\s*\*\s*(\w+)$', expr.strip())
        if m:
            x = m.group(1) or m.group(2)
            return True, TACInstruction(
                op      = TACOp.ASSIGN,
                result  = instr.result,
                op1     = x,
                comment = f"strength: *1 → identity"
            )

        return False, instr