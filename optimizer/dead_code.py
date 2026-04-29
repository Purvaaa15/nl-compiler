"""
optimizer/dead_code.py — Dead Code Elimination (DCE) pass

Removes ASSIGN instructions whose result variable (temporary)
is never used anywhere after its definition.

Example:
    BEFORE:
        t1 = READ int
        t2 = 5 + 3        ← t2 never used again
        n  = t1
    AFTER:
        t1 = READ int
        n  = t1
"""

from ir.tac_instruction import TACInstruction, TACOp
from .base_pass import BasePass


# These ops are never removable — they have side effects
SIDE_EFFECT_OPS = {
    TACOp.PRINT, TACOp.READ,
    TACOp.CALL,  TACOp.BUILTIN,
    TACOp.RETURN,TACOp.GOTO,
    TACOp.IF_GOTO, TACOp.IFN_GOTO,
    TACOp.LABEL,
    TACOp.FUNC_BEGIN, TACOp.FUNC_END,
    TACOp.PARAM, TACOp.NOP,
}


def _collect_uses(instructions: list[TACInstruction]) -> set[str]:
    """
    Collect every variable name that appears as an operand (i.e. is READ).
    These are the "live" variables — their definitions must be kept.
    """
    uses = set()
    for instr in instructions:
        if instr.op1:
            # Extract all identifiers from op1 (could be an expression)
            uses.update(_extract_vars(instr.op1))
        if instr.op2:
            uses.update(_extract_vars(instr.op2))
        # Labels used in jumps
        if instr.op in (TACOp.GOTO, TACOp.IF_GOTO, TACOp.IFN_GOTO):
            if instr.result:
                uses.add(instr.result)
    return uses


def _extract_vars(expr: str) -> set[str]:
    """
    Extract all identifier tokens from an expression string.
    e.g. 'n * factorial(n - 1)' → {'n', 'factorial'}
    """
    import re
    return set(re.findall(r'\b([a-zA-Z_][a-zA-Z0-9_]*)\b', expr))


class DeadCodeElimination(BasePass):

    @property
    def name(self) -> str:
        return "Dead Code Elimination"

    @property
    def description(self) -> str:
        return "Removes assignments whose results are never used"

    def run(self, instructions: list[TACInstruction]) -> tuple[list[TACInstruction], int]:
        """
        Two-pass algorithm:
        Pass 1: collect all variable uses across the entire instruction list
        Pass 2: remove ASSIGN instructions where result is a temp (t1, t2...)
                and that temp never appears in any use
        """
        uses    = _collect_uses(instructions)
        optimized = []
        changes   = 0

        for instr in instructions:
            # Never remove side-effectful instructions
            if instr.op in SIDE_EFFECT_OPS:
                optimized.append(instr)
                continue

            # Only consider removing pure assignments to temporaries
            if (instr.op == TACOp.ASSIGN
                    and instr.result
                    and instr.result.startswith("t")
                    and instr.result[1:].isdigit()
                    and instr.result not in uses):
                # This temp is written but never read — dead code
                changes += 1
                continue  # skip = eliminate

            optimized.append(instr)

        return optimized, changes