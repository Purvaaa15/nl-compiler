"""
ast_viewer/viewer.py — Prints the AST as a tree in the terminal
and exports it as JSON for the web UI.
"""

import json
from ast_nodes.nodes import ASTNode, ProgramNode


class ASTViewer:
    """
    Two outputs:
      1. print_tree()  — coloured terminal tree (great for demos)
      2. to_json()     — JSON string for the web visualizer
    """

    # ── Terminal tree ──────────────────────────────────────────────────────
    def print_tree(self, node: ASTNode, indent: int = 0, last: bool = True):
        """Prints an indented tree with box-drawing characters."""
        connector = "└── " if last else "├── "
        prefix    = "    " * indent

        label = self._node_label(node)
        print(f"{prefix}{connector if indent > 0 else ''}{label}")

        kids = node.children()
        for i, child in enumerate(kids):
            is_last = (i == len(kids) - 1)
            self.print_tree(child, indent + 1, is_last)

    def _node_label(self, node: ASTNode) -> str:
        """Human-readable label for each node type."""
        t = node.node_type

        if t == "Program":
            return f"[Program]  source='{node.source[:40]}'"
        if t == "Function":
            params = ", ".join(f"{p.name}:{p.data_type}" for p in node.params)
            return f"[Function]  {node.name}({params}) -> {node.return_type}"
        if t == "Param":
            return f"[Param]  {node.name} : {node.data_type}"
        if t == "Input":
            return f"[Input]  {node.var_name} : {node.data_type}  prompt='{node.prompt}'"
        if t == "Output":
            return f"[Output]  '{node.label}' <- {node.expression}"
        if t == "Assign":
            return f"[Assign]  {node.var_name} = {node.expression}"
        if t == "Condition":
            return f"[Condition]  if ({node.condition})"
        if t == "Loop":
            return f"[Loop]  for {node.variable} in range({node.start}, {node.end})"
        if t == "Return":
            return f"[Return]  {node.expression}"
        if t == "RecursiveCall":
            args = ", ".join(node.arguments)
            return f"[RecursiveCall]  {node.function_name}({args})"
        if t == "Operation":
            ops = ", ".join(node.operands)
            return f"[Operation]  {node.result_var} = {node.operation}({ops})"

        return f"[{t}]"

    # ── JSON export ────────────────────────────────────────────────────────
    def to_json(self, node: ASTNode) -> str:
        """Converts the AST to a JSON string for the web UI."""
        return json.dumps(self._to_dict(node), indent=2)

    def _to_dict(self, node: ASTNode) -> dict:
        """Recursively converts a node to a dict."""
        base = {"type": node.node_type, "children": []}

        t = node.node_type
        if t == "Program":
            base["source"]   = node.source
            base["language"] = node.language
        elif t == "Function":
            base["name"]        = node.name
            base["return_type"] = node.return_type
        elif t == "Param":
            base["name"]      = node.name
            base["data_type"] = node.data_type
        elif t == "Input":
            base["var_name"]  = node.var_name
            base["data_type"] = node.data_type
            base["prompt"]    = node.prompt
        elif t == "Output":
            base["expression"] = node.expression
            base["label"]      = node.label
        elif t == "Assign":
            base["var_name"]   = node.var_name
            base["expression"] = node.expression
        elif t == "Condition":
            base["condition"] = node.condition
        elif t == "Loop":
            base["loop_type"] = node.loop_type
            base["variable"]  = node.variable
            base["start"]     = node.start
            base["end"]       = node.end
        elif t == "Return":
            base["expression"] = node.expression
        elif t == "Operation":
            base["operation"]  = node.operation
            base["operands"]   = node.operands
            base["result_var"] = node.result_var

        base["children"] = [self._to_dict(c) for c in node.children()]
        return base

    def summary(self, node: ASTNode) -> dict:
        """Returns a quick stats summary of the AST."""
        counts = {}
        self._count_nodes(node, counts)
        return {
            "total_nodes": sum(counts.values()),
            "node_types":  counts,
            "depth":       self._depth(node),
        }

    def _count_nodes(self, node: ASTNode, counts: dict):
        t = node.node_type
        counts[t] = counts.get(t, 0) + 1
        for child in node.children():
            self._count_nodes(child, counts)

    def _depth(self, node: ASTNode) -> int:
        if not node.children():
            return 1
        return 1 + max(self._depth(c) for c in node.children())