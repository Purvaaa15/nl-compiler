"""
tests/test_phase3.py — Tests for IR / TAC generation
Run: python -m pytest tests/test_phase3.py -v
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import unittest
from lexer           import Lexer
from parser          import Parser
from semantic        import SemanticAnalyzer
from ast_builder     import ASTBuilder
from ir              import TACGenerator, TACInstruction, TACOp


class TestTACGenerator(unittest.TestCase):

    def setUp(self):
        self.lexer    = Lexer()
        self.parser   = Parser()
        self.analyzer = SemanticAnalyzer()
        self.builder  = ASTBuilder()
        self.gen      = TACGenerator()

    def _generate(self, sentence, lang="python"):
        tokens   = self.lexer.tokenize(sentence)
        intent   = self.parser.parse(tokens, sentence)
        result   = self.analyzer.analyze(intent)
        ast_root = self.builder.build(result.intent, lang)
        return self.gen.generate(ast_root)

    def _ops(self, instrs):
        return [i.op for i in instrs]

    def test_factorial_has_func_begin_end(self):
        instrs = self._generate("print factorial of a number")
        ops = self._ops(instrs)
        self.assertIn(TACOp.FUNC_BEGIN, ops)
        self.assertIn(TACOp.FUNC_END,   ops)

    def test_factorial_has_return(self):
        instrs = self._generate("print factorial of a number")
        ops = self._ops(instrs)
        self.assertIn(TACOp.RETURN, ops)

    def test_factorial_has_condition(self):
        instrs = self._generate("print factorial of a number")
        ops = self._ops(instrs)
        self.assertIn(TACOp.IFN_GOTO, ops)
        self.assertIn(TACOp.LABEL,    ops)

    def test_fibonacci_has_loop(self):
        instrs = self._generate("print fibonacci series")
        ops = self._ops(instrs)
        self.assertIn(TACOp.GOTO,  ops)
        self.assertIn(TACOp.LABEL, ops)
        self.assertIn(TACOp.GTE,   ops)

    def test_input_emits_read(self):
        instrs = self._generate("print factorial of a number")
        ops = self._ops(instrs)
        self.assertIn(TACOp.READ, ops)

    def test_output_emits_print(self):
        instrs = self._generate("print factorial of a number")
        ops = self._ops(instrs)
        self.assertIn(TACOp.PRINT, ops)

    def test_sort_emits_builtin(self):
        instrs = self._generate("sort an array")
        ops = self._ops(instrs)
        self.assertIn(TACOp.BUILTIN, ops)

    def test_temp_vars_are_sequential(self):
        instrs = self._generate("print factorial of a number")
        results = [i.result for i in instrs if i.result and i.result.startswith("t")]
        nums = [int(r[1:]) for r in results]
        if nums:
            self.assertEqual(nums, list(range(1, len(nums) + 1)))

    def test_labels_are_sequential(self):
        instrs = self._generate("check if a number is prime")
        labels = [i.result for i in instrs
                  if i.op == TACOp.LABEL and i.result]
        nums = [int(l[1:]) for l in labels if l[1:].isdigit()]
        if nums:
            self.assertEqual(sorted(nums), list(range(1, len(nums) + 1)))

    def test_format_returns_string(self):
        instrs  = self._generate("print factorial of a number")
        output  = TACGenerator.format(instrs)
        self.assertIsInstance(output, str)
        self.assertIn("THREE ADDRESS CODE", output)

    def test_all_actions_generate_tac(self):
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
        ]
        for sentence in cases:
            with self.subTest(sentence=sentence):
                instrs = self._generate(sentence)
                self.assertGreater(len(instrs), 0)
                self.assertIsInstance(instrs[0], TACInstruction)


if __name__ == "__main__":
    unittest.main(verbosity=2)