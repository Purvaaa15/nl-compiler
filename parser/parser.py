"""
parser/parser.py  —  Stage 2: Parsing & Intent Extraction

Reads the token stream from the Lexer and builds an Intent object
describing what the user wants to compute.

Intent is the compiler's internal representation before code generation.
"""

from dataclasses import dataclass, field
from lexer.token_types import Token, TokenType


# ── Token → Action mapping ────────────────────────────────────────────────
OPERATION_MAP: dict[str, str] = {
    "factorial":   "factorial",
    "fibonacci":   "fibonacci",
    "fib":         "fibonacci",
    "prime":       "prime",
    "palindrome":  "palindrome",
    "reverse":     "reverse",
    "sum":         "sum",
    "average":     "average",
    "mean":        "average",
    "sort":        "sort",
    "bubble sort": "sort",
    "max":         "max_min",
    "min":         "max_min",
    "maximum":     "max_min",
    "minimum":     "max_min",
    "vowel":       "vowels",
    "vowels":      "vowels",
    "even":        "even_odd",
    "odd":         "even_odd",
    "power":       "power",
    "square":      "power",
    "cube":        "power",
    "lcm":         "lcm_gcd",
    "gcd":         "lcm_gcd",
    "binary":      "binary",
    "decimal":     "binary",
    "count":       "vowels",
    "uppercase":   "case_convert",
    "lowercase":   "case_convert",
    "capitalize":  "case_convert",
    "anagram":     "anagram",
    "armstrong":   "armstrong",
    "duplicate":   "duplicates",
    "unique":      "duplicates",
    "frequency":   "frequency",
    "ascii":       "ascii",
    # ── Math operations ───────────────────────────────────────────────
    "add":            "add_sub",
    "addition":       "add_sub",
    "subtract":       "add_sub",
    "subtraction":    "add_sub",
    "multiply":       "multiply_div",
    "multiplication": "multiply_div",
    "divide":         "multiply_div",
    "division":       "multiply_div",
    "modulo":         "modulo",
    "remainder":      "modulo",

    # ── Geometry ──────────────────────────────────────────────────────
    "area":           "area",
    "perimeter":      "perimeter",
    "circumference":  "area",
    "circle":         "area",
    "rectangle":      "area",
    "triangle":       "area",
    "hypotenuse":     "hypotenuse",
    "pythagorean":    "hypotenuse",
    "distance":       "hypotenuse",

    # ── Conversion ────────────────────────────────────────────────────
    "celsius":        "temp_convert",
    "fahrenheit":     "temp_convert",
    "temperature":    "temp_convert",
    "swap":           "swap",

    # ── Number properties ─────────────────────────────────────────────
    "leap":           "leap_year",
    "digits":         "digit_sum",
    "strong":         "strong_number",
    "perfect":        "perfect_number",
    "abundant":       "perfect_number",
    "deficient":      "perfect_number",
}


@dataclass
class Intent:
    """
    The compiler's internal representation of what the user wants.

    This is passed between all pipeline stages.
    Think of it as a simplified AST node for a single computation request.
    """
    action:      str | None = None       # e.g. "factorial", "sort"
    input_type:  str        = "number"   # e.g. "number", "string", "list"
    output_mode: str        = "print"    # "print" | "return"
    has_loop:    bool       = False      # does it need iteration?
    has_cond:    bool       = False      # does it need a condition?
    identifiers: list[str]  = field(default_factory=list)  # variable names found
    confidence:  int        = 0          # 0–100, how sure are we?
    raw_input:   str        = ""         # original sentence

    def is_valid(self) -> bool:
        return self.action is not None and self.confidence > 0

    def summary(self) -> str:
        return (
            f"Action={self.action}, "
            f"InputType={self.input_type}, "
            f"Loop={self.has_loop}, "
            f"Condition={self.has_cond}, "
            f"Confidence={self.confidence}%"
        )


class Parser:
    """
    Consumes a list of Tokens and produces an Intent.

    Strategy:
      1. Scan for OPERATION tokens first (highest confidence)
      2. Fuzzy-match raw words against OPERATION_MAP (medium confidence)
      3. Detect data type, loop, condition flags
      4. Collect any IDENTIFIER tokens (variable names)
    """

    def parse(self, tokens: list[Token], raw_input: str = "") -> Intent:
        intent = Intent(raw_input=raw_input)

        # ── Pass 1: direct OPERATION token match ──────────────────────────
        for token in tokens:
            if token.type == TokenType.OPERATION:
                mapped = OPERATION_MAP.get(token.value.lower())
                if mapped:
                    intent.action     = mapped
                    intent.confidence = 95
                    break

        # ── Pass 2: fuzzy word scan ────────────────────────────────────────
        if not intent.action:
            raw = raw_input.lower()
            for keyword, action in OPERATION_MAP.items():
                if keyword in raw:
                    intent.action     = action
                    intent.confidence = 70
                    break

        # ── Pass 3: input type from DATATYPE tokens ────────────────────────
        for token in tokens:
            if token.type == TokenType.DATATYPE:
                val = token.value.lower()
                if val in ("string", "str", "text", "char", "character"):
                    intent.input_type = "string"
                elif val in ("list", "array", "sequence"):
                    intent.input_type = "list"
                elif val in ("float", "double"):
                    intent.input_type = "float"
                else:
                    intent.input_type = "number"
                break

        # ── Pass 4: action-based type override (runs AFTER token scan) ────
        # These always win — the operation defines the required type
        STRING_OPS = {"palindrome", "reverse", "vowels", "anagram",
                      "case_convert", "ascii", "frequency", "duplicates"}
        LIST_OPS   = {"sort", "max_min", "sum", "average",
                      "duplicates", "frequency"}

        if intent.action in STRING_OPS:
            intent.input_type = "string"
        if intent.action in LIST_OPS:
            intent.input_type = "list"

        # ── Pass 5: loop detection ────────────────────────────────────────
        intent.has_loop = any(t.type == TokenType.LOOP for t in tokens)

        # ── Pass 6: condition detection ───────────────────────────────────
        intent.has_cond = any(t.type == TokenType.CONDITION for t in tokens)

        # ── Pass 7: collect identifiers ───────────────────────────────────
        intent.identifiers = [
            t.value for t in tokens
            if t.type == TokenType.IDENTIFIER
        ]

        return intent


if __name__ == "__main__":
    import sys, os
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
    from lexer.lexer import Lexer
    from parser.parser import Parser

    lexer  = Lexer()
    parser = Parser()

    tests = [
        "print factorial of a number",
        "check if a number is prime",
        "print fibonacci series",
        "reverse a string",
        "find sum of a list",
        "sort an array",
        "count vowels in a given text",
        "find average of numbers",
        "convert number to binary",
        "check if string is palindrome",
        "find lcm and gcd of two numbers",
        "completely unknown gibberish here",
    ]

    print(f"\n{'='*60}")
    print("  Parser self-test")
    print(f"{'='*60}")
    for sentence in tests:
        tokens = lexer.tokenize(sentence)
        intent = parser.parse(tokens, sentence)
        status = "OK" if intent.is_valid() else "FAIL"
        print(f"  [{status}]  '{sentence}'")
        print(f"       -> {intent.summary()}")
    print(f"{'='*60}\n")