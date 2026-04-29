"""
main.py  —  Command-line interface for LinguaCode

Run:
    python main.py
    python main.py --lang c
    python main.py --lang js
"""

import argparse
from compiler import Compiler


BANNER = """
╔══════════════════════════════════════════════════════╗
║         ✦  LinguaCode — NL Compiler v2.0  ✦          ║
║   Type English → get executable code instantly       ║
║   Commands:  lang python|c|js    quit    help        ║
╚══════════════════════════════════════════════════════╝
"""

HELP_TEXT = """
  Examples you can try:
    print factorial of a number
    check if a number is prime
    print fibonacci series
    reverse a string
    find sum of a list
    sort an array
    count vowels in a string
    convert number to binary
    find lcm and gcd of two numbers
    check if string is palindrome
    find average of numbers
"""


def run_cli(language: str = "python", show_ast: bool = False,
            show_ir: bool = False, show_opt: bool = False):
    compiler = Compiler()
    print(BANNER)
    print(f"  Output language: {language.upper()}")
    print(f"  Type 'help' to see examples.\n")

    while True:
        try:
            raw = input(f"  [{language.upper()}] ➜  ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n  Goodbye!\n")
            break

        if not raw:
            continue

        cmd = raw.lower()

        if cmd in ("quit", "exit", "q"):
            print("\n  Goodbye!\n")
            break

        if cmd == "help":
            print(HELP_TEXT)
            continue

        if cmd.startswith("lang "):
            new_lang = cmd.split()[-1]
            if new_lang in ("python", "c", "js"):
                language = new_lang
                print(f"\n  ✓ Switched to {language.upper()}\n")
            else:
                print("  ⚠ Unknown language. Choose: python | c | js\n")
            continue

        result = compiler.compile(raw, language)

        print(f"\n  ┌─────────────────────────────────────────────────")
        print(f"  │  Action     : {result.action}")
        print(f"  │  Input type : {result.input_type}")
        print(f"  │  Confidence : {result.confidence}%")
        print(f"  │  Tokens     : {result.tokens_count}")
        print(f"  │  Time       : {result.time_ms} ms")
        print(f"  │  Status     : {'✓ Success' if result.success else '✗ Failed'}")
        print(f"  ├─────────────────────────────────────────────────")
        
        if result.success:
            for line in result.code.splitlines():
                print(f"  │  {line}")
        else:
            print(f"  │  Compilation failed — see diagnostics below.")

        print(f"  └─────────────────────────────────────────────────")

        if result.diagnostics:
            print(result.diagnostics)

        print()

        if show_ast and result.success:
            from ast_builder import ASTBuilder
            from ast_viewer  import ASTViewer
            from parser.parser import Intent
            builder  = ASTBuilder()
            viewer   = ASTViewer()
            # rebuild from result for display
            print(f"\n  ┌─ AST Tree ───────────────────────────────────────")
            import json
            ast_data = json.loads(result.ast_json)

            def print_ast(node, indent=0, last=True):
                conn   = "└── " if last else "├── "
                prefix = "    " * indent
                label  = f"[{node['type']}]"
                extras = {k: v for k, v in node.items() if k not in ("type","children")}
                detail = "  " + "  ".join(f"{k}={v}" for k,v in extras.items()) if extras else ""
                print(f"  │  {prefix}{conn if indent>0 else ''}{label}{detail}")
                kids = node.get("children", [])
                for i, child in enumerate(kids):
                    print_ast(child, indent+1, i == len(kids)-1)

            print_ast(ast_data)
            summ = result.ast_summary
            print(f"  │")
            print(f"  │  Total nodes : {summ.get('total_nodes')}")
            print(f"  │  Tree depth  : {summ.get('depth')}")
            print(f"  └─────────────────────────────────────────────────")

            if show_ir and result.success:
                print(f"\n  ┌─ IR / Three Address Code ────────────────────────")
                for line in result.ir_code.splitlines():
                    print(f"  │  {line}")
                print(f"  └─────────────────────────────────────────────────")

            if show_opt and result.success:
                print(f"\n  ┌─ Optimizer Report ───────────────────────────────")
                for line in result.opt_report.splitlines():
                    print(f"  │  {line}")
                print(f"  │")
                print(f"  │  Optimized IR:")
                for line in result.ir_optimized.splitlines():
                    print(f"  │    {line}")
                print(f"  └─────────────────────────────────────────────────")

def main():
    arg_parser = argparse.ArgumentParser(description="LinguaCode NL Compiler")
    arg_parser.add_argument("--lang", default="python", choices=["python","c","js"])
    arg_parser.add_argument("--ast", action="store_true", help="Show AST tree")
    arg_parser.add_argument("--ir", action="store_true", help="Show IR/TAC output")
    arg_parser.add_argument("--opt", action="store_true", help="Show optimizer report")
    args = arg_parser.parse_args()
    run_cli(args.lang, args.ast, args.ir, args.opt)

if __name__ == "__main__":
    main()