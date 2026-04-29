"""
tests/test_phase2.py — Tests for AST builder and viewer
Run: python -m pytest tests/test_phase2.py -v
"""

import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import unittest
from lexer        import Lexer
from parser       import Parser
from semantic     import SemanticAnalyzer
from ast_builder  import ASTBuilder
from ast_viewer   import ASTViewer
from ast_nodes    import ProgramNode, FunctionNode


class TestASTBuilder(unittest.TestCase):

    def setUp(self):
        self.lexer    = Lexer()
        self.parser   = Parser()
        self.analyzer = SemanticAnalyzer()
        self.builder  = ASTBuilder()
        self.viewer   = ASTViewer()

    def _build(self, sentence, lang="python"):
        tokens = self.lexer.tokenize(sentence)
        intent = self.parser.parse(tokens, sentence)
        result = self.analyzer.analyze(intent)
        self.assertTrue(result.passed, f"Semantic failed for: {sentence}")
        return self.builder.build(result.intent, lang)

    def test_root_is_program_node(self):
        ast = self._build("print factorial of a number")
        self.assertIsInstance(ast, ProgramNode)

    def test_factorial_has_function_node(self):
        ast = self._build("print factorial of a number")
        types = [n.node_type for n in ast.body]
        self.assertIn("Function", types)

    def test_fibonacci_has_loop(self):
        ast = self._build("print fibonacci series")
        def find_loop(nodes):
            for n in nodes:
                if n.node_type == "Loop": return True
                if find_loop(n.children()): return True
            return False
        self.assertTrue(find_loop(ast.body))

    def test_prime_has_condition(self):
        ast = self._build("check if a number is prime")
        def find_cond(nodes):
            for n in nodes:
                if n.node_type == "Condition": return True
                if find_cond(n.children()): return True
            return False
        self.assertTrue(find_cond(ast.body))

    def test_ast_json_is_valid(self):
        ast  = self._build("print factorial of a number")
        j    = self.viewer.to_json(ast)
        data = json.loads(j)
        self.assertEqual(data["type"], "Program")
        self.assertIn("children", data)

    def test_ast_summary(self):
        ast  = self._build("print factorial of a number")
        summ = self.viewer.summary(ast)
        self.assertIn("total_nodes", summ)
        self.assertIn("depth", summ)
        self.assertGreater(summ["total_nodes"], 3)
        self.assertGreater(summ["depth"], 2)

    def test_all_actions_build_without_error(self):
        cases = [
            "print factorial of a number",
            "check if a number is prime",
            "print fibonacci series",
            "reverse a string",
            "find sum of a list",
            "sort an array",
            "count vowels in a string",
            "convert number to binary",
            "find average of numbers",
            "check if string is palindrome",
        ]
        for sentence in cases:
            with self.subTest(sentence=sentence):
                ast = self._build(sentence)
                self.assertIsInstance(ast, ProgramNode)
                self.assertGreater(len(ast.body), 0)

    def test_c_language_builds(self):
        ast = self._build("print factorial of a number", lang="c")
        self.assertEqual(ast.language, "c")

    def test_js_language_builds(self):
        ast = self._build("print fibonacci series", lang="js")
        self.assertEqual(ast.language, "js")


if __name__ == "__main__":
    unittest.main(verbosity=2)