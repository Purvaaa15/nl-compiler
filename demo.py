"""
demo.py — Automated demo showing all pipeline stages

Run: python demo.py
     python demo.py --lang c
     python demo.py --lang java
"""

import argparse
import time
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from compiler        import Compiler
from ast_viewer      import ASTViewer
from ast_nodes.nodes import ProgramNode


# ── Color codes for terminal ───────────────────────────────────────────────
class C:
    RESET  = "\033[0m"
    BOLD   = "\033[1m"
    DIM    = "\033[2m"
    RED    = "\033[91m"
    GREEN  = "\033[92m"
    YELLOW = "\033[93m"
    BLUE   = "\033[94m"
    PURPLE = "\033[95m"
    CYAN   = "\033[96m"
    WHITE  = "\033[97m"


def header(title: str, color=C.PURPLE):
    width = 58
    print(f"\n{color}{'═' * width}{C.RESET}")
    print(f"{color}  {title}{C.RESET}")
    print(f"{color}{'═' * width}{C.RESET}\n")


def section(title: str, color=C.CYAN):
    print(f"\n{color}  ── {title} {'─' * (48 - len(title))}{C.RESET}\n")


def success(msg):
    print(f"  {C.GREEN}✓{C.RESET}  {msg}")


def info(msg):
    print(f"  {C.BLUE}ℹ{C.RESET}  {msg}")


def show_code(code: str, max_lines: int = 20):
    lines = code.strip().splitlines()
    shown = lines[:max_lines]
    for i, line in enumerate(shown, 1):
        print(f"  {C.DIM}{i:>3}{C.RESET}  {C.WHITE}{line}{C.RESET}")
    if len(lines) > max_lines:
        print(f"  {C.DIM}  ... ({len(lines) - max_lines} more lines){C.RESET}")


def show_tac(tac: str, max_lines: int = 25):
    for line in tac.strip().splitlines()[:max_lines]:
        if line.strip().startswith("FUNC") or line.strip().startswith("END"):
            print(f"  {C.BLUE}{line}{C.RESET}")
        elif line.strip().endswith(":") and not line.strip().startswith(" "):
            print(f"  {C.YELLOW}{line}{C.RESET}")
        elif ";" in line:
            code_part, comment = line.split(";", 1)
            print(f"  {C.WHITE}{code_part}{C.RESET}{C.DIM};{comment}{C.RESET}")
        elif line.strip().startswith("─") or "THREE ADDRESS" in line:
            print(f"  {C.DIM}{line}{C.RESET}")
        else:
            print(f"  {C.WHITE}{line}{C.RESET}")


# ── Demo cases ────────────────────────────────────────────────────────────
DEMO_CASES = [
    ("print factorial of a number",   "python"),
    ("check if a number is prime",     "python"),
    ("print fibonacci series",         "c"),
    ("reverse a string",               "java"),
    ("sort an array",                  "python"),
    ("count vowels in a string",       "python"),
]


def run_demo(language_override: str | None = None):
    compiler = Compiler()
    viewer   = ASTViewer()

    header("✦  LinguaCode — Full Pipeline Demo  ✦")
    print(f"  Demonstrating all {C.PURPLE}7 compiler stages{C.RESET} on {len(DEMO_CASES)} examples.\n")
    print(f"  Stages:")
    stages = [
        "1. Lexer        → tokenizes English input",
        "2. Parser       → extracts intent",
        "3. Semantic     → validates + type-checks",
        "4. AST Builder  → constructs syntax tree",
        "5. IR Generator → produces 3-address code",
        "6. Optimizer    → constant fold + DCE + strength reduction",
        "7. Code Gen     → outputs target language code",
    ]
    for s in stages:
        print(f"  {C.DIM}{s}{C.RESET}")

    input(f"\n  {C.YELLOW}Press Enter to start the demo...{C.RESET}")

    for idx, (sentence, lang) in enumerate(DEMO_CASES, 1):
        lang = language_override or lang

        header(
            f"Example {idx}/{len(DEMO_CASES)}: '{sentence}'  [{lang.upper()}]",
            color=C.PURPLE
        )

        # ── Compile ────────────────────────────────────────────────────────
        t0     = time.perf_counter()
        result = compiler.compile(sentence, lang)
        elapsed = round((time.perf_counter() - t0) * 1000, 2)

        if not result.success:
            print(f"  {C.RED}✗ Compilation failed:{C.RESET}")
            print(f"  {result.diagnostics}")
            continue

        # ── Stage 1: Tokens ────────────────────────────────────────────────
        section("Stage 1 — Lexer Tokens", C.CYAN)
        from lexer import Lexer
        tokens = Lexer().tokenize(sentence)
        token_str = "  "
        for t in tokens:
            color = {
                "VERB":       C.PURPLE,
                "OPERATION":  C.CYAN,
                "DATATYPE":   C.YELLOW,
                "LOOP":       C.RED,
                "CONDITION":  C.GREEN,
                "CONJUNCTION":C.DIM,
            }.get(t.type.name, C.WHITE)
            token_str += f"{color}[{t.value}:{t.type.name}]{C.RESET} "
        print(token_str)

        # ── Stage 2: Intent ────────────────────────────────────────────────
        section("Stage 2 — Parser Intent", C.CYAN)
        print(f"  {C.DIM}action     :{C.RESET} {C.PURPLE}{result.action}{C.RESET}")
        print(f"  {C.DIM}input_type :{C.RESET} {C.YELLOW}{result.input_type}{C.RESET}")
        print(f"  {C.DIM}language   :{C.RESET} {C.BLUE}{lang.upper()}{C.RESET}")
        print(f"  {C.DIM}confidence :{C.RESET} {C.GREEN}{result.confidence}%{C.RESET}")

        # ── Stage 3: AST summary ───────────────────────────────────────────
        section("Stage 3 — AST Summary", C.CYAN)
        summ = result.ast_summary
        print(f"  {C.DIM}total nodes:{C.RESET} {C.WHITE}{summ.get('total_nodes', '?')}{C.RESET}")
        print(f"  {C.DIM}tree depth :{C.RESET} {C.WHITE}{summ.get('depth', '?')}{C.RESET}")
        print(f"  {C.DIM}node types :{C.RESET}", end="")
        for ntype, count in (summ.get("node_types", {}) or {}).items():
            print(f"  {C.YELLOW}{ntype}{C.RESET}×{count}", end="")
        print()

        # ── Stage 4: IR/TAC ────────────────────────────────────────────────
        section("Stage 4 — IR / Three Address Code", C.CYAN)
        show_tac(result.ir_code)

        # ── Stage 5: Optimizer ─────────────────────────────────────────────
        section("Stage 5 — Optimizer Report", C.CYAN)
        for line in result.opt_report.strip().splitlines():
            if "TOTAL" in line:
                print(f"  {C.YELLOW}{line}{C.RESET}")
            elif "Reduction" in line:
                print(f"  {C.GREEN}{line}{C.RESET}")
            elif line.strip().startswith("─"):
                print(f"  {C.DIM}{line}{C.RESET}")
            else:
                print(f"  {line}")

        # ── Stage 6: Optimized IR ──────────────────────────────────────────
        section("Stage 6 — Optimized IR", C.CYAN)
        show_tac(result.ir_optimized, max_lines=15)

        # ── Stage 7: Generated Code ────────────────────────────────────────
        section(f"Stage 7 — Generated {lang.upper()} Code", C.CYAN)
        show_code(result.code)

        # ── Summary ────────────────────────────────────────────────────────
        print(f"\n  {C.GREEN}✓ Compiled in {elapsed}ms{C.RESET}  |  "
              f"{C.DIM}{result.tokens_count} tokens  |  "
              f"{summ.get('total_nodes','?')} AST nodes  |  "
              f"confidence {result.confidence}%{C.RESET}")

        if idx < len(DEMO_CASES):
            input(f"\n  {C.YELLOW}Press Enter for next example...{C.RESET}")

    # ── Error recovery demo ────────────────────────────────────────────────
    header("Bonus: Error Recovery Demo", C.RED)
    from error_recovery import ErrorRecoverySuggester
    bad_inputs = [
        "prant factoral of a numbr",
        "is this numebr primee",
        "fibonaci sereies",
    ]
    suggester = ErrorRecoverySuggester()
    for bad in bad_inputs:
        result_s = suggester.suggest(bad)
        print(f"  {C.RED}Input    :{C.RESET} '{bad}'")
        print(f"  {C.GREEN}Matched  :{C.RESET} {result_s.get('matched_keyword','?')}")
        print(f"  {C.YELLOW}Suggest  :{C.RESET} {result_s.get('did_you_mean','?')}")
        print(f"  {C.DIM}Reason   : {result_s.get('explanation','')[:80]}{C.RESET}")
        print()

    header("✦  Demo Complete!", C.GREEN)
    print(f"  {C.GREEN}All pipeline stages demonstrated successfully.{C.RESET}")
    print(f"\n  To run the web UI:  {C.YELLOW}python run.py{C.RESET}")
    print(f"  To run tests:       {C.YELLOW}python run.py --test{C.RESET}")
    print(f"  To run CLI:         {C.YELLOW}python run.py --cli{C.RESET}\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="LinguaCode Demo")
    parser.add_argument("--lang", default=None,
                        choices=["python","c","js","java"],
                        help="Override output language for all examples")
    args = parser.parse_args()
    run_demo(args.lang)