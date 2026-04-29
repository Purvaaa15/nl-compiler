"""
ir/tac_generator.py — Stage 3: TAC Generator

Walks the AST and emits a flat list of TACInstructions.
This is the heart of Phase 3.
"""

from ast_nodes.nodes import (
    ASTNode, ProgramNode, FunctionNode, ParamNode,
    InputNode, OutputNode, AssignNode, ConditionNode,
    LoopNode, ReturnNode, RecursiveCallNode, OperationNode,
)
from .tac_instruction import TACInstruction, TACOp


class TACGenerator:
    """
    Walks the AST top-down and emits TAC instructions.

    Maintains:
        _temp_count  : counter for temporary variables (t1, t2, ...)
        _label_count : counter for labels (L1, L2, ...)
        _instructions: the flat output list
    """

    def __init__(self):
        self._temp_count  = 0
        self._label_count = 0
        self._instructions: list[TACInstruction] = []

    # ── Public entry point ─────────────────────────────────────────────────
    def generate(self, root: ProgramNode) -> list[TACInstruction]:
        """Walks the full AST and returns the TAC instruction list."""
        self._temp_count  = 0
        self._label_count = 0
        self._instructions = []

        self._emit(TACInstruction(
            TACOp.NOP,
            comment=f"TAC for: {root.source} [{root.language.upper()}]"
        ))

        for node in root.body:
            self._visit(node)

        return self._instructions

    # ── Helpers ────────────────────────────────────────────────────────────
    def _new_temp(self) -> str:
        self._temp_count += 1
        return f"t{self._temp_count}"

    def _new_label(self) -> str:
        self._label_count += 1
        return f"L{self._label_count}"

    def _emit(self, instr: TACInstruction):
        self._instructions.append(instr)

    # ── Node visitor dispatcher ────────────────────────────────────────────
    def _visit(self, node: ASTNode) -> str | None:
        """Dispatch to the correct visitor method. Returns result var if any."""
        method = getattr(self, f"_visit_{node.node_type}", self._visit_default)
        return method(node)

    def _visit_default(self, node: ASTNode):
        self._emit(TACInstruction(TACOp.NOP, comment=f"unhandled: {node.node_type}"))

    # ── Visitors ───────────────────────────────────────────────────────────

    def _visit_Function(self, node: FunctionNode):
        self._emit(TACInstruction(TACOp.FUNC_BEGIN, result=node.name))
        for param in node.params:
            self._emit(TACInstruction(TACOp.PARAM, op1=f"{param.name}:{param.data_type}"))
        for child in node.body:
            self._visit(child)
        self._emit(TACInstruction(TACOp.FUNC_END, result=node.name))

    def _visit_Param(self, node: ParamNode):
        pass  # handled inside _visit_Function

    def _visit_Input(self, node: InputNode):
        tmp = self._new_temp()
        self._emit(TACInstruction(
            TACOp.READ,
            result = tmp,
            op1    = node.data_type,
            comment = f'prompt: "{node.prompt}"'
        ))
        self._emit(TACInstruction(
            TACOp.ASSIGN,
            result = node.var_name,
            op1    = tmp,
        ))

    def _visit_Output(self, node: OutputNode):
        self._emit(TACInstruction(
            TACOp.PRINT,
            op1 = node.expression,
            op2 = node.label,
        ))

    def _visit_Assign(self, node: AssignNode):
        # Check if expression is a function call
        if "(" in node.expression and ")" in node.expression:
            func_name = node.expression.split("(")[0].strip()
            args      = node.expression.split("(")[1].rstrip(")").strip()
            tmp = self._new_temp()
            self._emit(TACInstruction(
                TACOp.CALL,
                result = tmp,
                op1    = func_name,
                op2    = args,
            ))
            self._emit(TACInstruction(
                TACOp.ASSIGN,
                result = node.var_name,
                op1    = tmp,
            ))
        # Check for binary operations
        elif any(op in node.expression for op in ["+", "-", "*", "/", "**", "%"]):
            tmp = self._new_temp()
            self._emit(TACInstruction(
                TACOp.ASSIGN,
                result  = tmp,
                op1     = node.expression,
                comment = "binary expr"
            ))
            self._emit(TACInstruction(
                TACOp.ASSIGN,
                result = node.var_name,
                op1    = tmp,
            ))
        else:
            self._emit(TACInstruction(
                TACOp.ASSIGN,
                result = node.var_name,
                op1    = node.expression,
            ))

    def _visit_Condition(self, node: ConditionNode):
        false_label = self._new_label()
        end_label   = self._new_label()

        # Evaluate condition into a temp
        cond_tmp = self._new_temp()
        self._emit(TACInstruction(
            TACOp.ASSIGN,
            result  = cond_tmp,
            op1     = node.condition,
            comment = "evaluate condition"
        ))

        # Branch if false
        self._emit(TACInstruction(
            TACOp.IFN_GOTO,
            result = false_label,
            op1    = cond_tmp,
        ))

        # True branch
        for child in node.true_branch:
            self._visit(child)
        self._emit(TACInstruction(TACOp.GOTO, result=end_label))

        # False branch
        self._emit(TACInstruction(TACOp.LABEL, result=false_label))
        for child in node.else_branch:
            self._visit(child)

        # End label
        self._emit(TACInstruction(TACOp.LABEL, result=end_label))

    def _visit_Loop(self, node: LoopNode):
        loop_label  = self._new_label()
        end_label   = self._new_label()
        iter_var    = node.variable

        # Init
        self._emit(TACInstruction(
            TACOp.ASSIGN,
            result = iter_var,
            op1    = node.start,
        ))

        # Loop top label
        self._emit(TACInstruction(TACOp.LABEL, result=loop_label))

        # Loop condition: if iter_var >= end GOTO end_label
        cond_tmp = self._new_temp()
        self._emit(TACInstruction(
            TACOp.GTE,
            result = cond_tmp,
            op1    = iter_var,
            op2    = node.end,
        ))
        self._emit(TACInstruction(
            TACOp.IF_GOTO,
            result = end_label,
            op1    = cond_tmp,
        ))

        # Loop body
        for child in node.body:
            self._visit(child)

        # Increment
        step_tmp = self._new_temp()
        self._emit(TACInstruction(
            TACOp.ADD,
            result = step_tmp,
            op1    = iter_var,
            op2    = node.step,
        ))
        self._emit(TACInstruction(
            TACOp.ASSIGN,
            result = iter_var,
            op1    = step_tmp,
        ))
        self._emit(TACInstruction(TACOp.GOTO, result=loop_label))

        # End label
        self._emit(TACInstruction(TACOp.LABEL, result=end_label))

    def _visit_Return(self, node: ReturnNode):
        # If expression is complex, assign to temp first
        if any(c in node.expression for c in ["(", "+", "-", "*"]):
            tmp = self._new_temp()
            self._emit(TACInstruction(
                TACOp.ASSIGN,
                result = tmp,
                op1    = node.expression,
            ))
            self._emit(TACInstruction(TACOp.RETURN, op1=tmp))
        else:
            self._emit(TACInstruction(TACOp.RETURN, op1=node.expression))

    def _visit_RecursiveCall(self, node: RecursiveCallNode):
        for arg in node.arguments:
            self._emit(TACInstruction(TACOp.PARAM, op1=arg))
        tmp = self._new_temp()
        self._emit(TACInstruction(
            TACOp.CALL,
            result = tmp,
            op1    = node.function_name,
            op2    = str(len(node.arguments)),
        ))
        return tmp

    def _visit_Operation(self, node: OperationNode):
        operands_str = ", ".join(node.operands)
        self._emit(TACInstruction(
            TACOp.BUILTIN,
            result = node.result_var,
            op1    = node.operation,
            op2    = operands_str,
        ))

    # ── Pretty printer ─────────────────────────────────────────────────────
    @staticmethod
    def format(instructions: list[TACInstruction]) -> str:
        """Returns a formatted string of all TAC instructions."""
        lines = []
        lines.append("─" * 50)
        lines.append("  THREE ADDRESS CODE (TAC / IR)")
        lines.append("─" * 50)
        for instr in instructions:
            line = str(instr)
            if instr.comment:
                line = f"{line:<35} ; {instr.comment}"
            lines.append(line)
        lines.append("─" * 50)
        return "\n".join(lines)