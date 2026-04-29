"""
error_recovery/suggester.py — Smart error recovery + suggestions

When the compiler can't parse an instruction, instead of just failing
it tries to:
  1. Find the closest matching supported operation (fuzzy match)
  2. Suggest a corrected instruction the user can try
  3. Explain what was misunderstood
"""

import re


# All supported operations and example phrasings
OPERATION_EXAMPLES: dict[str, list[str]] = {
    "factorial":   ["print factorial of a number",
                    "calculate factorial of n"],
    "fibonacci":   ["print fibonacci series",
                    "generate fibonacci sequence"],
    "prime":       ["check if a number is prime",
                    "determine if n is prime"],
    "palindrome":  ["check if string is palindrome",
                    "check if a word is palindrome"],
    "reverse":     ["reverse a string",
                    "reverse the string"],
    "sum":         ["find sum of a list",
                    "calculate sum of numbers"],
    "average":     ["find average of numbers",
                    "calculate mean of a list"],
    "sort":        ["sort an array",
                    "sort a list of numbers"],
    "max_min":     ["find max and min of a list",
                    "find maximum and minimum"],
    "vowels":      ["count vowels in a string",
                    "count vowels in text"],
    "even_odd":    ["check if a number is even or odd",
                    "determine if n is even"],
    "power":       ["calculate power of a number",
                    "compute base to the exponent"],
    "lcm_gcd":     ["find lcm and gcd of two numbers",
                    "calculate lcm gcd"],
    "binary":      ["convert number to binary",
                    "convert decimal to binary"],
}

# All known operation keywords
ALL_KEYWORDS = [
    "factorial", "fibonacci", "fib", "prime", "palindrome",
    "reverse", "sum", "average", "mean", "sort", "max", "min",
    "vowel", "vowels", "even", "odd", "power", "square", "cube",
    "lcm", "gcd", "binary", "decimal",
]


def _similarity(a: str, b: str) -> float:
    """
    Simple character-level Jaccard similarity between two strings.
    Returns 0.0 to 1.0.
    """
    if not a or not b:
        return 0.0
    set_a = set(a.lower())
    set_b = set(b.lower())
    intersection = len(set_a & set_b)
    union        = len(set_a | set_b)
    return intersection / union if union else 0.0


def _word_overlap(sentence: str, example: str) -> float:
    """Count how many words from example appear in sentence."""
    s_words = set(re.findall(r'\b\w+\b', sentence.lower()))
    e_words = set(re.findall(r'\b\w+\b', example.lower()))
    if not e_words:
        return 0.0
    return len(s_words & e_words) / len(e_words)


class ErrorRecoverySuggester:
    """
    Given a sentence that failed to compile, produces helpful suggestions.

    Usage:
        suggester = ErrorRecoverySuggester()
        result    = suggester.suggest("prant factoral of numebr")
        # → SuggestionResult with closest matches and fix hints
    """

    def suggest(self, sentence: str) -> dict:
        """
        Analyze a failed sentence and return suggestions.

        Returns dict with:
            matched_keyword  : closest keyword found
            suggestions      : list of example sentences to try
            explanation      : human-readable explanation
            did_you_mean     : single best suggestion
        """
        sentence_lower = sentence.lower()
        words          = re.findall(r'\b\w+\b', sentence_lower)

        # ── Step 1: direct keyword scan ───────────────────────────────────
        for word in words:
            for kw in ALL_KEYWORDS:
                if word == kw:
                    return self._build_result(kw, sentence, "exact")

        # ── Step 2: fuzzy match each word against keywords ────────────────
        best_kw    = None
        best_score = 0.0

        for word in words:
            for kw in ALL_KEYWORDS:
                score = _similarity(word, kw)
                if score > best_score and score > 0.55:
                    best_score = score
                    best_kw    = kw

        if best_kw:
            return self._build_result(best_kw, sentence, "fuzzy", best_score)

        # ── Step 3: whole-sentence overlap against all examples ───────────
        best_action = None
        best_overlap = 0.0

        for action, examples in OPERATION_EXAMPLES.items():
            for example in examples:
                overlap = _word_overlap(sentence, example)
                if overlap > best_overlap:
                    best_overlap = overlap
                    best_action  = action

        if best_action and best_overlap > 0.3:
            return self._build_result(best_action, sentence, "overlap", best_overlap)

        # ── Step 4: no match at all ───────────────────────────────────────
        return {
            "matched_keyword": None,
            "suggestions":     [ex[0] for ex in list(OPERATION_EXAMPLES.values())[:5]],
            "explanation":     (
                "Could not identify any supported operation in your input. "
                "Try phrasing your instruction more clearly."
            ),
            "did_you_mean":    None,
        }

    def _build_result(
        self, keyword: str, original: str,
        match_type: str, score: float = 1.0
    ) -> dict:
        # Find which action this keyword maps to
        from parser.parser import OPERATION_MAP
        action = OPERATION_MAP.get(keyword, keyword)

        # Get example sentences for this action
        suggestions = OPERATION_EXAMPLES.get(action, [
            f"try: {keyword} of a number"
        ])

        # Build explanation
        if match_type == "exact":
            explanation = (
                f"Found keyword '{keyword}' but the full instruction "
                f"couldn't be parsed. Try one of the examples below."
            )
        elif match_type == "fuzzy":
            explanation = (
                f"'{original}' looks similar to '{keyword}' "
                f"(similarity: {score:.0%}). Did you mean one of these?"
            )
        else:
            explanation = (
                f"Your input partially matches '{action}' operations "
                f"({score:.0%} word overlap). Try one of these:"
            )

        return {
            "matched_keyword": keyword,
            "action":          action,
            "suggestions":     suggestions,
            "explanation":     explanation,
            "did_you_mean":    suggestions[0] if suggestions else None,
            "confidence":      round(score * 100),
        }