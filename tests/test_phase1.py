"""
tests/test_phase1.py  —  Test suite for Phase 1

Run with:   python -m pytest tests/test_phase1.py -v
Or:         python tests/test_phase1.py
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import unittest
from lexer import Lexer
from lexer.token_types import TokenType
from parser import Parser
from semantic import SemanticAnalyzer
from compiler import Compiler


class TestLexer(unittest.TestCase):

    def setUp(self):
        self.lexer = Lexer()

    def test_operation_tagged(self):
        tokens = self.lexer.tokenize("print factorial")
        types = [t.type for t in tokens]
        self.assertIn(TokenType.OPERATION, types)

    def test_verb_tagged(self):
        tokens = self.lexer.tokenize("print hello")
        self.assertEqual(tokens[0].type, TokenType.VERB)

    def test_datatype_tagged(self):
        tokens = self.lexer.tokenize("a number")
        types = [t.type for t in tokens]
        self.assertIn(TokenType.DATATYPE, types)

    def test_empty_input(self):
        tokens = self.lexer.tokenize("")
        self.assertEqual(tokens, [])

    def test_number_literal(self):
        tokens = self.lexer.tokenize("first 10 terms")
        types = [t.type for t in tokens]
        self.assertIn(TokenType.NUMBER, types)


class TestParser(unittest.TestCase):

    def setUp(self):
        self.lexer = Lexer()
        self.parser = Parser()

    def _parse(self, sentence):
        tokens = self.lexer.tokenize(sentence)
        return self.parser.parse(tokens, sentence)

    def test_factorial(self):
        intent = self._parse("print factorial of a number")
        self.assertEqual(intent.action, "factorial")
        self.assertGreaterEqual(intent.confidence, 90)

    def test_fibonacci(self):
        intent = self._parse("print fibonacci series")
        self.assertEqual(intent.action, "fibonacci")

    def test_prime(self):
        intent = self._parse("check if a number is prime")
        self.assertEqual(intent.action, "prime")

    def test_palindrome(self):
        intent = self._parse("check if string is palindrome")
        self.assertEqual(intent.action, "palindrome")

    def test_sort(self):
        intent = self._parse("sort an array")
        self.assertEqual(intent.action, "sort")

    def test_unknown(self):
        intent = self._parse("completely random gibberish here")
        self.assertIsNone(intent.action)

    def test_string_type_inference(self):
        intent = self._parse("reverse a string")
        self.assertEqual(intent.input_type, "string")

    def test_list_type_inference(self):
        intent = self._parse("sort an array")
        self.assertEqual(intent.input_type, "list")


class TestSemanticAnalyzer(unittest.TestCase):

    def setUp(self):
        self.lexer = Lexer()
        self.parser = Parser()
        self.analyzer = SemanticAnalyzer()

    def _analyze(self, sentence):
        tokens = self.lexer.tokenize(sentence)
        intent = self.parser.parse(tokens, sentence)
        return self.analyzer.analyze(intent)

    def test_valid_factorial(self):
        result = self._analyze("print factorial of a number")
        self.assertTrue(result.passed)

    def test_invalid_unknown(self):
        result = self._analyze("completely random gibberish")
        self.assertFalse(result.passed)
        self.assertTrue(len(result.errors) > 0)

    def test_type_mismatch_corrected(self):
        # Parser already corrects "sort" to list type before semantic stage.
        # So semantic analysis passes cleanly with no warnings needed.
        # We verify it passes and the type is correct.
        result = self._analyze("sort a string")
        self.assertTrue(result.passed)
        self.assertEqual(result.intent.input_type, "list")


class TestFullPipeline(unittest.TestCase):

    def setUp(self):
        self.compiler = Compiler()

    def test_python_factorial(self):
        result = self.compiler.compile("print factorial of a number", "python")
        self.assertTrue(result.success)
        self.assertIn("def factorial", result.code)

    def test_c_prime(self):
        result = self.compiler.compile("check if a number is prime", "c")
        self.assertTrue(result.success)
        self.assertIn("#include", result.code)

    def test_js_fibonacci(self):
        result = self.compiler.compile("print fibonacci series", "js")
        self.assertTrue(result.success)
        self.assertIn("function", result.code)

    def test_invalid_input(self):
        result = self.compiler.compile("xyz abc qrs", "python")
        self.assertFalse(result.success)

    def test_all_operations_python(self):
        cases = [
            "print factorial of a number",
            "check if a number is prime",
            "print fibonacci series",
            "reverse a string",
            "find sum of a list",
            "sort an array",
            "count vowels in a string",
            "convert number to binary",
            "check if string is palindrome",
            "find average of numbers",
        ]

        for sentence in cases:
            with self.subTest(sentence=sentence):
                result = self.compiler.compile(sentence, "python")
                self.assertTrue(
                    result.success,
                    msg=f"FAILED for: '{sentence}'\n{result.diagnostics}"
                )


if __name__ == "__main__":
    unittest.main(verbosity=2)