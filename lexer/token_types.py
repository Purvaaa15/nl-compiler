"""
lexer/token_types.py
Defines every token type the lexer can emit.
Think of this as your compiler's "alphabet".
"""

from enum import Enum, auto


class TokenType(Enum):
    # ── Action verbs ──────────────────────────────────────────────────────
    VERB        = auto()   # print, display, calculate, find, check ...

    # ── Operations / algorithms ───────────────────────────────────────────
    OPERATION   = auto()   # factorial, fibonacci, prime, sort ...

    # ── Data types ────────────────────────────────────────────────────────
    DATATYPE    = auto()   # number, integer, string, list, array ...

    # ── Control flow keywords ─────────────────────────────────────────────
    LOOP        = auto()   # for, while, each, every, repeat ...
    CONDITION   = auto()   # if, whether, when, check ...

    # ── Literals ──────────────────────────────────────────────────────────
    NUMBER      = auto()   # 42, 3.14
    STRING_LIT  = auto()   # "hello"

    # ── Identifiers ───────────────────────────────────────────────────────
    IDENTIFIER  = auto()   # variable names: n, x, arr ...

    # ── Conjunctions / filler ─────────────────────────────────────────────
    CONJUNCTION = auto()   # and, or, of, the, a, an, its, with, in

    # ── Unknown ───────────────────────────────────────────────────────────
    UNKNOWN     = auto()   # anything not matched


class Token:
    """
    A single token produced by the Lexer.

    Attributes:
        type     (TokenType) : what kind of token this is
        value    (str)       : the actual word from the sentence
        position (int)       : word index in the original sentence
    """
    def __init__(self, token_type: TokenType, value: str, position: int = 0):
        self.type     = token_type
        self.value    = value
        self.position = position

    def __repr__(self):
        return f"Token({self.type.name}, '{self.value}', pos={self.position})"

    def __eq__(self, other):
        if isinstance(other, Token):
            return self.type == other.type and self.value == other.value
        return False