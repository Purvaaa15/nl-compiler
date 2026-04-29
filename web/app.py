"""
web/app.py — Flask REST API + serves the UI

Endpoints:
    GET  /                  → serves index.html
    POST /api/compile       → full pipeline, returns JSON
    GET  /api/plugins       → list all registered plugins
    POST /api/report        → generate downloadable text report
    GET  /api/health        → health check
"""

import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from flask import Flask, request, jsonify, render_template, Response  # type: ignore[reportMissingImports]
from compiler import Compiler
from plugins  import registry

# ── Load all plugins on startup ───────────────────────────────────────────
print("\n  Loading plugins...")
registry.load_all()
print(f"  {len(registry)} plugin(s) loaded.\n")

app      = Flask(__name__)
compiler = Compiler()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/health")
def health():
    return jsonify({
        "status":   "ok",
        "version":  "3.0",
        "plugins":  len(registry),
    })


@app.route("/api/plugins")
def get_plugins():
    """Returns list of all registered language plugins."""
    builtin = [
        {"id":"python","name":"Python","extension":"py","version":"built-in"},
        {"id":"c",     "name":"C",     "extension":"c", "version":"built-in"},
        {"id":"js",    "name":"JavaScript","extension":"js","version":"built-in"},
    ]
    plugin_list = registry.list_all()
    return jsonify({"builtin": builtin, "plugins": plugin_list})


@app.route("/api/compile", methods=["POST"])
def compile_route():
    data     = request.get_json()
    sentence = (data.get("sentence") or "").strip()
    language = (data.get("language") or "python").lower()

    if not sentence:
        return jsonify({"success": False, "error": "Empty input"}), 400

    # Check if it's a plugin language
    if language not in ("python", "c", "js") and registry.has(language):
        return compile_with_plugin(sentence, language)

    result = compiler.compile(sentence, language)

    from lexer import Lexer
    tokens    = Lexer().tokenize(sentence)
    token_list = [{"word": t.value, "tag": t.type.name} for t in tokens]

    return jsonify({
        "success":      result.success,
        "code":         result.code,
        "language":     result.language,
        "action":       result.action,
        "input_type":   result.input_type,
        "confidence":   result.confidence,
        "time_ms":      result.time_ms,
        "tokens":       token_list,
        "tokens_count": result.tokens_count,
        "ast":          json.loads(result.ast_json) if result.ast_json else {},
        "ast_summary":  result.ast_summary,
        "ir_code":      result.ir_code,
        "ir_optimized": result.ir_optimized,
        "opt_report":   result.opt_report,
        "diagnostics":  result.diagnostics,
        "suggestions":  result.suggestions,
    })


def compile_with_plugin(sentence: str, language: str):
    """Handle compilation for plugin languages."""
    import time
    from lexer    import Lexer
    from parser   import Parser
    from semantic import SemanticAnalyzer
    from ast_builder import ASTBuilder
    from ast_viewer  import ASTViewer
    from ir          import TACGenerator
    from optimizer   import Optimizer
    import json

    t0 = time.perf_counter()

    lexer    = Lexer()
    parser   = Parser()
    analyzer = SemanticAnalyzer()
    plugin   = registry.get(language)

    tokens     = lexer.tokenize(sentence)
    intent     = parser.parse(tokens, sentence)
    sem_result = analyzer.analyze(intent)

    token_list = [{"word": t.value, "tag": t.type.name} for t in tokens]

    if not sem_result.passed:
        from error_recovery import ErrorRecoverySuggester
        suggestions = ErrorRecoverySuggester().suggest(sentence)
        return jsonify({
            "success":      False,
            "diagnostics":  "\n".join(sem_result.errors),
            "suggestions":  suggestions,
            "tokens":       token_list,
            "tokens_count": len(tokens),
            "confidence":   0,
            "input_type":   intent.input_type,
            "action":       intent.action,
            "language":     language,
        })

    if intent.action not in plugin.supported_actions():
        return jsonify({
            "success":      False,
            "diagnostics":  (
                f"Plugin '{plugin.language_name}' does not support "
                f"'{intent.action}'. Supported: "
                f"{', '.join(plugin.supported_actions())}"
            ),
            "tokens":       token_list,
            "tokens_count": len(tokens),
            "confidence":   intent.confidence,
            "input_type":   intent.input_type,
            "action":       intent.action,
            "language":     language,
        })

    # ── Build AST ──────────────────────────────────────────────────────────
    builder  = ASTBuilder()
    viewer   = ASTViewer()
    ast_root = builder.build(sem_result.intent, language)
    ast_json = viewer.to_json(ast_root)
    ast_summ = viewer.summary(ast_root)

    # ── Generate IR ────────────────────────────────────────────────────────
    tac_gen    = TACGenerator()
    tac_instrs = tac_gen.generate(ast_root)
    ir_code    = TACGenerator.format(tac_instrs)

    # ── Optimize IR ────────────────────────────────────────────────────────
    optimizer            = Optimizer()
    opt_instrs, opt_result = optimizer.optimize(tac_instrs)
    ir_optimized         = TACGenerator.format(opt_instrs)
    opt_report           = opt_result.report()

    # ── Generate code via plugin ───────────────────────────────────────────
    code    = plugin.generate(sem_result.intent)
    elapsed = round((time.perf_counter() - t0) * 1000, 2)

    return jsonify({
        "success":      True,
        "code":         code,
        "language":     language,
        "action":       intent.action,
        "input_type":   intent.input_type,
        "confidence":   intent.confidence,
        "time_ms":      elapsed,
        "tokens":       token_list,
        "tokens_count": len(tokens),
        "ast":          json.loads(ast_json),
        "ast_summary":  ast_summ,
        "ir_code":      ir_code,
        "ir_optimized": ir_optimized,
        "opt_report":   opt_report,
        "diagnostics":  "",
        "suggestions":  {},
    })


@app.route("/api/report", methods=["POST"])
def generate_report():
    """Generates a full text report of a compilation."""
    try:
        data     = request.get_json(force=True, silent=True) or {}
        sentence = (data.get("sentence") or "").strip()
        language = (data.get("language") or "python").lower()

        if not sentence:
            return jsonify({"error": "Empty input"}), 400

        result = compiler.compile(sentence, language)

        lines = [
            "=" * 60,
            "  LINGUACODE — COMPILATION REPORT",
            "=" * 60,
            f"  Input    : {sentence}",
            f"  Language : {language.upper()}",
            f"  Action   : {result.action or 'unknown'}",
            f"  Status   : {'SUCCESS' if result.success else 'FAILED'}",
            f"  Time     : {result.time_ms}ms",
            f"  Tokens   : {result.tokens_count}",
            "",
            "─" * 60,
            "  GENERATED CODE",
            "─" * 60,
            result.code or "(none)",
            "",
            "─" * 60,
            "  INTERMEDIATE REPRESENTATION (TAC)",
            "─" * 60,
            result.ir_code or "(none)",
            "",
            "─" * 60,
            "  OPTIMIZED IR",
            "─" * 60,
            result.ir_optimized or "(none)",
            "",
            "─" * 60,
            "  OPTIMIZER REPORT",
            "─" * 60,
            result.opt_report or "(none)",
            "",
            "─" * 60,
            "  DIAGNOSTICS",
            "─" * 60,
            result.diagnostics or "No issues.",
            "=" * 60,
        ]

        report_text = "\n".join(lines)
        action_name = result.action or "unknown"

        return Response(
            report_text,
            mimetype = "text/plain; charset=utf-8",
            headers  = {
                "Content-Disposition": (
                    f'attachment; filename="linguacode_{action_name}.txt"'
                ),
                "Access-Control-Allow-Origin": "*",
            }
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    port  = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_ENV") != "production"
    print(f"\n  ✦  LinguaCode Web UI v3.0")
    print(f"  Open: http://localhost:{port}\n")
    app.run(debug=debug, host="0.0.0.0", port=port)