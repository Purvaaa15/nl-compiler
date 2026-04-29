"""
ir/tac_instruction.py — Three Address Code instruction definitions

Every operation in the program becomes one of these flat instructions.
This is the compiler's "assembly language" before real code generation.

Format: result = operand1  operator  operand2
Examples:
    t1 = a + b
    t2 = CALL factorial, n
    IF t3 GOTO L1
    PRINT t4
"""

from dataclasses import dataclass, field
from enum import Enum, auto


class TACOp(Enum):
    """Every possible TAC operation."""
    # ── Arithmetic ────────────────────────────────────────────────────
    ADD      = auto()   # result = op1 + op2
    SUB      = auto()   # result = op1 - op2
    MUL      = auto()   # result = op1 * op2
    DIV      = auto()   # result = op1 / op2
    MOD      = auto()   # result = op1 % op2
    POW      = auto()   # result = op1 ** op2
    NEG      = auto()   # result = -op1

    # ── Assignment ────────────────────────────────────────────────────
    ASSIGN   = auto()   # result = op1

    # ── Comparison ────────────────────────────────────────────────────
    EQ       = auto()   # result = op1 == op2
    NEQ      = auto()   # result = op1 != op2
    LT       = auto()   # result = op1 < op2
    LTE      = auto()   # result = op1 <= op2
    GT       = auto()   # result = op1 > op2
    GTE      = auto()   # result = op1 >= op2

    # ── Logical ───────────────────────────────────────────────────────
    AND      = auto()   # result = op1 AND op2
    OR       = auto()   # result = op1 OR op2
    NOT      = auto()   # result = NOT op1

    # ── Control flow ──────────────────────────────────────────────────
    LABEL    = auto()   # LABEL: L1
    GOTO     = auto()   # GOTO L1
    IF_GOTO  = auto()   # IF cond GOTO L1
    IFN_GOTO = auto()   # IF NOT cond GOTO L1

    # ── Functions ─────────────────────────────────────────────────────
    FUNC_BEGIN = auto() # FUNC_BEGIN factorial
    FUNC_END   = auto() # FUNC_END factorial
    PARAM      = auto() # PARAM n
    CALL       = auto() # result = CALL factorial, n
    RETURN     = auto() # RETURN value

    # ── I/O ───────────────────────────────────────────────────────────
    READ     = auto()   # result = READ int  (input from user)
    PRINT    = auto()   # PRINT value

    # ── Built-in operations ───────────────────────────────────────────
    BUILTIN  = auto()   # result = BUILTIN sum, numbers

    # ── Array ─────────────────────────────────────────────────────────
    ARRAY_LOAD  = auto()  # result = arr[index]
    ARRAY_STORE = auto()  # arr[index] = value

    # ── No-op ─────────────────────────────────────────────────────────
    NOP      = auto()   # NOP (used as placeholder)


@dataclass
class TACInstruction:
    """
    A single Three Address Code instruction.

    Fields:
        op      : the operation (TACOp enum)
        result  : where the output goes (variable name or label)
        op1     : first operand
        op2     : second operand (optional)
        comment : optional human-readable annotation
    """
    op:      TACOp
    result:  str | None = None
    op1:     str | None = None
    op2:     str | None = None
    comment: str        = ""

    def __str__(self) -> str:
        """Human-readable TAC format."""
        op = self.op

        if op == TACOp.LABEL:
            return f"{self.result}:"

        if op == TACOp.GOTO:
            return f"    GOTO {self.result}"

        if op == TACOp.IF_GOTO:
            return f"    IF {self.op1} GOTO {self.result}"

        if op == TACOp.IFN_GOTO:
            return f"    IF NOT {self.op1} GOTO {self.result}"

        if op == TACOp.FUNC_BEGIN:
            return f"\nFUNC {self.result}:"

        if op == TACOp.FUNC_END:
            return f"END {self.result}\n"

        if op == TACOp.PARAM:
            return f"    PARAM {self.op1}"

        if op == TACOp.CALL:
            return f"    {self.result} = CALL {self.op1}, {self.op2 or ''}"

        if op == TACOp.RETURN:
            return f"    RETURN {self.op1 or ''}"

        if op == TACOp.READ:
            return f"    {self.result} = READ {self.op1}"

        if op == TACOp.PRINT:
            label = f'"{self.op2}" ' if self.op2 else ""
            return f"    PRINT {label}{self.op1}"

        if op == TACOp.ASSIGN:
            return f"    {self.result} = {self.op1}"

        if op == TACOp.BUILTIN:
            return f"    {self.result} = BUILTIN {self.op1}, {self.op2}"

        if op == TACOp.NOP:
            return f"    NOP"

        # Arithmetic / comparison / logical
        OP_SYMBOLS = {
            TACOp.ADD: "+",  TACOp.SUB: "-",
            TACOp.MUL: "*",  TACOp.DIV: "/",
            TACOp.MOD: "%",  TACOp.POW: "**",
            TACOp.NEG: "-",
            TACOp.EQ:  "==", TACOp.NEQ: "!=",
            TACOp.LT:  "<",  TACOp.LTE: "<=",
            TACOp.GT:  ">",  TACOp.GTE: ">=",
            TACOp.AND: "AND",TACOp.OR:  "OR",
            TACOp.NOT: "NOT",
        }
        sym = OP_SYMBOLS.get(op, op.name)

        if op == TACOp.NEG or op == TACOp.NOT:
            return f"    {self.result} = {sym} {self.op1}"

        if self.op2:
            return f"    {self.result} = {self.op1} {sym} {self.op2}"

        return f"    {self.result} = {self.op1}"