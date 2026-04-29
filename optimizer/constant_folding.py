"""
optimizer/constant_folding.py — Constant Folding pass

If both operands of an expression are known constants,
evaluate the expression at compile time.

Example:
    BEFORE:  t1 = 2 + 3
    AFTER:   t1 = 5

    BEFORE:  t2 = 10 % 2
    AFTER:   t2 = 0
"""

import re
from ir.tac_instruction import TACInstruction, TACOp
from .base_pass import BasePass


# Operators we can safely evaluate at compile time
FOLDABLE_OPS = {
    TACOp.ADD: lambda a, b: a + b,
    TACOp.SUB: lambda a, b: a - b,
    TACOp.MUL: lambda a, b: a * b,
    TACOp.DIV: lambda a, b: a / b if b != 0 else None,
    TACOp.MOD: lambda a, b: a % b if b != 0 else None,
    TACOp.POW: lambda a, b: a ** b,
    TACOp.EQ:  lambda a, b: 1 if a == b else 0,
    TACOp.NEQ: lambda a, b: 1 if a != b else 0,
    TACOp.LT:  lambda a, b: 1 if a < b  else 0,
    TACOp.LTE: lambda a, b: 1 if a <= b else 0,
    TACOp.GT:  lambda a, b: 1 if a > b  else 0,
    TACOp.GTE: lambda a, b: 1 if a >= b else 0,
}


def _to_number(s: str) -> float | None:
    """Try to parse a string as a number. Returns None if not a constant."""
    try:
        return float(s)
    except (ValueError, TypeError):
        return None


def _fold_assign_expr(expr: str) -> str | None:
    """
    Try to fold a simple binary expression string like '2 + 3' or '10 % 2'.
    Returns the folded value as string, or None if not foldable.
    """
    # Match: number OP number
    pattern = r'^\s*(-?\d+\.?\d*)\s*([\+\-\*\/\%\*\*]+)\s*(-?\d+\.?\d*)\s*$'
    m = re.match(pattern, expr)
    if not m:
        return None

    a   = float(m.group(1))
    sym = m.group(2)
    b   = float(m.group(3))

    op_map = {
        '+': lambda x,y: x+y,
        '-': lambda x,y: x-y,
        '*': lambda x,y: x*y,
        '/': lambda x,y: x/y if y!=0 else None,
        '%': lambda x,y: x%y if y!=0 else None,
        '**':lambda x,y: x**y,
    }

    fn = op_map.get(sym)
    if fn is None:
        return None

    result = fn(a, b)
    if result is None:
        return None

    # Return as int string if whole number
    if result == int(result):
        return str(int(result))
    return str(result)


class ConstantFolding(BasePass):

    @property
    def name(self) -> str:
        return "Constant Folding"

    @property
    def description(self) -> str:
        return "Evaluates constant expressions at compile time"

    def run(self, instructions: list[TACInstruction]) -> tuple[list[TACInstruction], int]:
        """
        Two strategies:
        1. Fold TACOp arithmetic instructions where both operands are constants
        2. Fold ASSIGN instructions where op1 is a constant expression string
        """
        optimized = []
        changes   = 0

        # Build a constant table: var_name → value (if known constant)
        const_table: dict[str, str] = {}

        for instr in instructions:

            # ── Strategy 1: fold arithmetic TAC ops ───────────────────────
            if instr.op in FOLDABLE_OPS and instr.op1 and instr.op2:
                # Substitute known constants
                op1_val = const_table.get(instr.op1, instr.op1)
                op2_val = const_table.get(instr.op2, instr.op2)

                a = _to_number(op1_val)
                b = _to_number(op2_val)

                if a is not None and b is not None:
                    fn     = FOLDABLE_OPS[instr.op]
                    result = fn(a, b)

                    if result is not None:
                        folded_val = str(int(result)) if result == int(result) else str(result)

                        new_instr = TACInstruction(
                            op      = TACOp.ASSIGN,
                            result  = instr.result,
                            op1     = folded_val,
                            comment = f"folded: {op1_val} {instr.op.name} {op2_val} = {folded_val}"
                        )
                        optimized.append(new_instr)

                        if instr.result:
                            const_table[instr.result] = folded_val
                        changes += 1
                        continue

            # ── Strategy 2: fold ASSIGN with expression string ─────────────
            if instr.op == TACOp.ASSIGN and instr.op1:
                # Substitute known constants in expression
                expr = instr.op1
                for var, val in const_table.items():
                    expr = re.sub(rf'\b{re.escape(var)}\b', val, expr)

                folded = _fold_assign_expr(expr)
                if folded is not None and folded != instr.op1:
                    new_instr = TACInstruction(
                        op      = TACOp.ASSIGN,
                        result  = instr.result,
                        op1     = folded,
                        comment = f"folded: {instr.op1} = {folded}"
                    )
                    optimized.append(new_instr)
                    if instr.result:
                        const_table[instr.result] = folded
                    changes += 1
                    continue

                # Track newly assigned constants
                if instr.result and _to_number(instr.op1) is not None:
                    const_table[instr.result] = instr.op1

            optimized.append(instr)

        return optimized, changes