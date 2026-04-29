"""
ast_nodes/nodes.py — AST Node definitions (fixed)
"""

from dataclasses import dataclass, field
from typing import List


# ── Base ──────────────────────────────────────────────────────────────────
@dataclass
class ASTNode:
    node_type: str = "Node"

    def children(self) -> list:
        return []

    def __str__(self):
        return f"{self.node_type}"


# ── Root ──────────────────────────────────────────────────────────────────
@dataclass
class ProgramNode(ASTNode):
    node_type: str  = "Program"
    source:    str  = ""
    language:  str  = "python"
    body:      list = field(default_factory=list)

    def children(self):
        return self.body


# ── Function definition ───────────────────────────────────────────────────
@dataclass
class FunctionNode(ASTNode):
    node_type:   str  = "Function"
    name:        str  = ""
    params:      list = field(default_factory=list)
    return_type: str  = "void"
    body:        list = field(default_factory=list)

    def children(self):
        return self.params + self.body


# ── Parameter ─────────────────────────────────────────────────────────────
@dataclass
class ParamNode(ASTNode):
    node_type: str = "Param"
    name:      str = "n"
    data_type: str = "int"

    def children(self):
        return []


# ── Input statement ───────────────────────────────────────────────────────
@dataclass
class InputNode(ASTNode):
    node_type: str = "Input"
    prompt:    str = ""
    var_name:  str = "n"
    data_type: str = "int"

    def children(self):
        return []


# ── Output / print statement ──────────────────────────────────────────────
@dataclass
class OutputNode(ASTNode):
    node_type:  str = "Output"
    expression: str = ""
    label:      str = ""

    def children(self):
        return []


# ── Assignment ────────────────────────────────────────────────────────────
@dataclass
class AssignNode(ASTNode):
    node_type:  str = "Assign"
    var_name:   str = ""
    expression: str = ""
    data_type:  str = "int"

    def children(self):
        return []


# ── Condition ─────────────────────────────────────────────────────────────
@dataclass
class ConditionNode(ASTNode):
    node_type:   str  = "Condition"
    condition:   str  = ""
    true_branch: list = field(default_factory=list)
    else_branch: list = field(default_factory=list)

    def children(self):
        return self.true_branch + self.else_branch


# ── Loop ──────────────────────────────────────────────────────────────────
@dataclass
class LoopNode(ASTNode):
    node_type: str  = "Loop"
    loop_type: str  = "for"
    variable:  str  = "i"
    start:     str  = "0"
    end:       str  = "n"
    step:      str  = "1"
    body:      list = field(default_factory=list)

    def children(self):
        return self.body


# ── Return ────────────────────────────────────────────────────────────────
@dataclass
class ReturnNode(ASTNode):
    node_type:  str = "Return"
    expression: str = ""

    def children(self):
        return []


# ── Recursive call ────────────────────────────────────────────────────────
@dataclass
class RecursiveCallNode(ASTNode):
    node_type:     str  = "RecursiveCall"
    function_name: str  = ""
    arguments:     list = field(default_factory=list)

    def children(self):
        return []


# ── Operation ─────────────────────────────────────────────────────────────
@dataclass
class OperationNode(ASTNode):
    node_type:  str  = "Operation"
    operation:  str  = ""
    operands:   list = field(default_factory=list)
    result_var: str  = "result"

    def children(self):
        return []