"""
lexer/lexer.py  —  Stage 1: Lexical Analysis

Converts a raw English sentence into a structured stream of Tokens.
Uses a priority-ordered list of (pattern, TokenType) pairs so that
longer/more-specific keywords are matched before shorter ones.
"""

import re
from .token_types import Token, TokenType


# ── Master keyword table (order matters — most specific first) ────────────
LEXER_RULES: list[tuple[re.Pattern, TokenType]] = [

    # Operations (must come before verbs — "sort" is both an op and a verb)
    (re.compile(
        r'\b(factorial|fibonacci|fib|prime|palindrome|reverse|'
        r'sum|average|mean|sort|bubble.sort|max|min|maximum|minimum|'
        r'vowel|vowels|even|odd|power|square|cube|lcm|gcd|binary|'
        r'decimal|hex|octal|ascii|uppercase|lowercase|capitalize|'
        r'count|frequency|unique|duplicate|anagram|armstrong)\b',
        re.IGNORECASE
    ), TokenType.OPERATION),

    # Verbs
    (re.compile(
        r'\b(print|display|show|output|write|calculate|compute|'
        r'find|check|determine|generate|create|produce|convert|'
        r'return|get|give|tell|make)\b',
        re.IGNORECASE
    ), TokenType.VERB),

    # Data types
    (re.compile(
        r'\b(number|integer|int|float|double|string|str|text|char|'
        r'character|list|array|sequence|series|digit|value)\b',
        re.IGNORECASE
    ), TokenType.DATATYPE),

    # Loop keywords
    (re.compile(
        r'\b(for|while|each|every|repeat|iterate|loop|times|series|sequence)\b',
        re.IGNORECASE
    ), TokenType.LOOP),

    # Condition keywords
    (re.compile(
        r'\b(if|whether|when|is|are|does|check|verify|validate)\b',
        re.IGNORECASE
    ), TokenType.CONDITION),

    # Number literals
    (re.compile(r'\b\d+(\.\d+)?\b'), TokenType.NUMBER),

    # String literals
    (re.compile(r'"[^"]*"|\'[^\']*\''), TokenType.STRING_LIT),

    # Conjunctions / filler words
    (re.compile(
        r'\b(factorial|fibonacci|fib|prime|palindrome|reverse|'
        r'sum|average|mean|sort|bubble.sort|max|min|maximum|minimum|'
        r'vowel|vowels|even|odd|power|square|cube|lcm|gcd|binary|'
        r'decimal|hex|octal|ascii|uppercase|lowercase|capitalize|'
        r'count|frequency|unique|duplicate|anagram|armstrong|'
        r'add|subtract|multiply|divide|modulo|remainder|'
        r'addition|subtraction|multiplication|division|'
        r'area|perimeter|circumference|circle|rectangle|triangle|'
        r'celsius|fahrenheit|temperature|convert|swap|'
        r'hypotenuse|pythagorean|distance|'
        r'digits|reverse.number|number.reverse|'
        r'strong|perfect|abundant|deficient|'
        r'leap|year|leap.year)\b',
        re.IGNORECASE
    ), TokenType.OPERATION),
]

# Single-letter variable names (n, x, i, etc.)
IDENTIFIER_PATTERN = re.compile(r'\b([a-z]|[a-z][a-z0-9_]+)\b', re.IGNORECASE)


class Lexer:
    """
    Transforms an English sentence into a list of Token objects.

    Usage:
        lexer  = Lexer()
        tokens = lexer.tokenize("print factorial of a number")
        # → [Token(VERB,'print'), Token(OPERATION,'factorial'), ...]
    """

    def __init__(self):
        self.rules = LEXER_RULES

    def tokenize(self, sentence: str) -> list[Token]:
        """
        Main entry point.
        Processes each word left-to-right, applying rules in priority order.
        """
        # Pre-process: lowercase, strip punctuation, split
        cleaned = re.sub(r"[^\w\s'\"-]", "", sentence.lower()).strip()
        words   = cleaned.split()

        tokens = []
        for position, word in enumerate(words):
            token = self._classify_word(word, position)
            tokens.append(token)

        return tokens

    def _classify_word(self, word: str, position: int) -> Token:
        """Try each rule in order; return the first match."""
        for pattern, token_type in self.rules:
            if pattern.fullmatch(word):
                return Token(token_type, word, position)

        # Single-letter or short words → IDENTIFIER (variable names)
        if IDENTIFIER_PATTERN.fullmatch(word) and len(word) <= 3:
            return Token(TokenType.IDENTIFIER, word, position)

        return Token(TokenType.UNKNOWN, word, position)

    def tokenize_verbose(self, sentence: str) -> list[Token]:
        """Same as tokenize() but prints a table for debugging."""
        tokens = self.tokenize(sentence)
        print(f"\n{'─'*52}")
        print(f"  Lexer output for: '{sentence}'")
        print(f"{'─'*52}")
        print(f"  {'POS':<4} {'WORD':<20} {'TYPE'}")
        print(f"  {'─'*4} {'─'*20} {'─'*16}")
        for t in tokens:
            print(f"  {t.position:<4} {t.value:<20} {t.type.name}")
        print(f"{'─'*52}\n")
        return tokens


# ── Self-test ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import sys, os
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
    from lexer.token_types import Token, TokenType

    lexer = Lexer()
    samples = [
        "print factorial of a number",
        "check if a number is prime",
        "print fibonacci series up to 10 terms",
        "reverse a string",
        "find sum of a list of integers",
        "sort an array in ascending order",
        "check if string is palindrome",
        "count vowels in a given text",
        "convert number to binary",
        "find lcm and gcd of two numbers",
    ]
    for s in samples:
        lexer.tokenize_verbose(s)