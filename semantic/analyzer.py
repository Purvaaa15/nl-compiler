"""
semantic/analyzer.py  —  Stage 3: Semantic Analysis

Validates the parsed Intent:
  • Is the requested operation actually supported?
  • Is the input type compatible with the operation?
  • Are there any logical contradictions?

Returns a SemanticResult which either passes (with possibly enriched intent)
or fails (with a list of human-readable error messages).
"""

from dataclasses import dataclass, field
from parser.parser import Intent


# ── Compatibility table: action → accepted input types ────────────────────
VALID_COMBINATIONS: dict[str, list[str]] = {
    "factorial":   ["number"],
    "fibonacci":   ["number"],
    "prime":       ["number"],
    "palindrome":  ["string", "number"],
    "reverse":     ["string", "list"],
    "sum":         ["list", "number"],
    "average":     ["list"],
    "sort":        ["list"],
    "max_min":     ["list"],
    "vowels":      ["string"],
    "even_odd":    ["number"],
    "power":       ["number"],
    "lcm_gcd":     ["number"],
    "binary":      ["number"],
    "case_convert":["string"],
    "anagram":     ["string"],
    "armstrong":   ["number"],
    "duplicates":  ["list", "string"],
    "frequency":   ["string", "list"],
    "ascii":       ["string", "number"],
    "add_sub":        ["number"],
    "multiply_div":   ["number"],
    "modulo":         ["number"],
    "area":           ["number"],
    "perimeter":      ["number"],
    "hypotenuse":     ["number"],
    "temp_convert":   ["number"],
    "swap":           ["number"],
    "leap_year":      ["number"],
    "digit_sum":      ["number"],
    "strong_number":  ["number"],
    "perfect_number": ["number"],
}

# All supported actions
SUPPORTED_ACTIONS = set(VALID_COMBINATIONS.keys())


@dataclass
class SemanticResult:
    """
    Outcome of semantic analysis.
    """
    passed: bool
    intent: Intent
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def __str__(self):
        status = "PASS" if self.passed else "FAIL"
        lines = [f"[{status}] Semantic analysis"]
        if self.errors:
            lines += [f"  ERROR: {e}" for e in self.errors]
        if self.warnings:
            lines += [f"  WARN : {w}" for w in self.warnings]
        return "\n".join(lines)


class SemanticAnalyzer:
    """
    Validates the Intent coming from the Parser.
    """

    def analyze(self, intent: Intent) -> SemanticResult:
        errors: list[str] = []
        warnings: list[str] = []

        # ── Check 1: action must be set ───────────────────────────────────
        if not intent.action:
            errors.append(
                "Could not identify a supported operation in your instruction. "
                "Try mentioning one of: factorial, fibonacci, prime, palindrome, "
                "reverse, sum, average, sort, vowels, even/odd, power, binary, lcm, gcd."
            )
            return SemanticResult(False, intent, errors, warnings)

        # ── Check 2: action must be supported ─────────────────────────────
        if intent.action not in SUPPORTED_ACTIONS:
            errors.append(
                f"'{intent.action}' is not yet implemented. "
                f"Supported: {', '.join(sorted(SUPPORTED_ACTIONS))}"
            )
            return SemanticResult(False, intent, errors, warnings)

        # ── Check 3: input type compatibility ─────────────────────────────
        valid_types = VALID_COMBINATIONS.get(intent.action, [])
        if valid_types and intent.input_type not in valid_types:
            corrected = valid_types[0]
            warnings.append(
                f"Input type '{intent.input_type}' is unusual for "
                f"'{intent.action}'. Auto-correcting to '{corrected}'."
            )
            intent.input_type = corrected

        # ── Check 4: low-confidence warnings ──────────────────────────────
        if intent.confidence < 75:
            warnings.append(
                f"Low confidence ({intent.confidence}%) — the instruction was "
                f"ambiguous. Matched '{intent.action}' via fuzzy search."
            )

        return SemanticResult(
            passed=len(errors) == 0,
            intent=intent,
            errors=errors,
            warnings=warnings,
        )


# ── Manual test runner ────────────────────────────────────────────────────
if __name__ == "__main__":
    import sys
    import os

    sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

    from lexer.lexer import Lexer
    from parser.parser import Parser

    lexer = Lexer()
    parser = Parser()
    analyzer = SemanticAnalyzer()

    tests = [
        "print factorial of a number",
        "sort a string",
        "completely unknown gibberish",
        "check if a number is prime",
    ]

    for sentence in tests:
        tokens = lexer.tokenize(sentence)
        intent = parser.parse(tokens, sentence)
        result = analyzer.analyze(intent)

        print(f"\n  Input: '{sentence}'")
        print(f"  {result}")