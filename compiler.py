"""
compiler.py  —  Master pipeline: wires all stages together

This is the single class you call from main.py and from the web API.
It runs: Lexer → Parser → SemanticAnalyzer → CodeGenerator
and returns a structured CompileResult.
"""

import time
from dataclasses import dataclass, field

from error_recovery import ErrorRecoverySuggester
from optimizer import Optimizer, OptimizationResult
from ir import TACGenerator
from lexer import Lexer
from parser import Parser
from semantic import SemanticAnalyzer
from codegen import get_generator
from errors import ErrorHandler
from ast_builder import ASTBuilder
from ast_viewer import ASTViewer


@dataclass
class CompileResult:
    """Everything the compiler produces for one input sentence."""
    success: bool
    code: str
    language: str
    action: str | None
    input_type: str
    confidence: int
    time_ms: float
    diagnostics: str
    tokens_count: int = 0
    raw_input: str = ""
    ast_json: str = ""
    ast_summary: dict = field(default_factory=dict)
    ir_code:       str  = ""
    ir_optimized:  str  = ""
    opt_report:    str  = ""
    suggestions: dict = field(default_factory=dict)


class Compiler:
    """
    The main compiler object. Instantiate once, call .compile() many times.
    """

    def __init__(self):
        self.lexer = Lexer()
        self.parser = Parser()
        self.analyzer = SemanticAnalyzer()
        self.errors = ErrorHandler()
        self.suggester = ErrorRecoverySuggester()

    def compile(self, sentence: str, language: str = "python") -> CompileResult:
        self.errors.clear()
        t0 = time.perf_counter()

        # ── Stage 1: Lex ────────────────────────────────────────────────
        tokens = self.lexer.tokenize(sentence)

        if not tokens:
            self.errors.add_error("Lexer", "Empty input — please enter an instruction.")
            return self._fail_result(language, sentence, t0)

        # ── Stage 2: Parse ──────────────────────────────────────────────
        intent = self.parser.parse(tokens, sentence)

        # ── Stage 3: Semantic analysis ──────────────────────────────────
        sem_result = self.analyzer.analyze(intent)

        for warning in sem_result.warnings:
            self.errors.add_warning("Semantic", warning)

        if not sem_result.passed:
            for error in sem_result.errors:
                self.errors.add_error(
                    "Semantic",
                    error,
                    hint="Try: 'print factorial of a number' or 'check if prime'"
                )
            return self._fail_result(language, sentence, t0, intent)

        # ── Stage 4: Build AST ──────────────────────────────────────────
        builder = ASTBuilder()
        viewer = ASTViewer()

        ast_root = builder.build(sem_result.intent, language)
        ast_json = viewer.to_json(ast_root)
        ast_summ = viewer.summary(ast_root)

        # ── Stage 5: Generate output code ─────────────────────────────────
        generator = get_generator(language)
        code = generator.generate(sem_result.intent)

        # ── Stage 6: Generate IR / TAC ────────────────────────────────────
        tac_gen    = TACGenerator()
        tac_instrs = tac_gen.generate(ast_root)
        ir_code    = TACGenerator.format(tac_instrs)

        # ── Stage 7: Optimize IR ──────────────────────────────────────────
        optimizer          = Optimizer()
        opt_instrs, opt_result = optimizer.optimize(tac_instrs)
        ir_optimized       = TACGenerator.format(opt_instrs)
        opt_report         = opt_result.report()

        elapsed = round((time.perf_counter() - t0) * 1000, 2)

        return CompileResult(
            success      = True,
            code         = code,
            language     = language,
            action       = intent.action,
            input_type   = intent.input_type,
            confidence   = intent.confidence,
            time_ms      = elapsed,
            diagnostics  = self.errors.report(),
            tokens_count = len(tokens),
            raw_input    = sentence,
            ast_json     = ast_json,
            ast_summary  = ast_summ,
            ir_code      = ir_code,
            ir_optimized = ir_optimized,
            opt_report   = opt_report
        )

    def _fail_result(self, language, sentence, t0, intent=None):
        elapsed = round((time.perf_counter() - t0) * 1000, 2)

        # ── Error recovery: suggest fixes ─────────────────────────────────
        suggester   = ErrorRecoverySuggester()
        suggestions = suggester.suggest(sentence)

        return CompileResult(
            success      = False,
            code         = "",
            language     = language,
            action       = intent.action if intent else None,
            input_type   = intent.input_type if intent else "unknown",
            confidence   = intent.confidence if intent else 0,
            time_ms      = elapsed,
            diagnostics  = self.errors.report(),
            raw_input    = sentence,
            suggestions  = suggestions,    # ← ADD
        )