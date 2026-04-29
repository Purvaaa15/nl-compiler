"""
run.py — LinguaCode launcher

Usage:
    python run.py          → starts web UI
    python run.py --cli    → starts CLI
    python run.py --demo   → runs automated demo
    python run.py --test   → runs all tests
"""

import argparse
import subprocess
import sys
import os


def start_web():
    print("\n" + "═" * 56)
    print("  ✦  LinguaCode — NL Compiler v3.0")
    print("═" * 56)
    print("  Mode    : Web UI")
    print("  URL     : http://localhost:5000")
    print("  Stop    : Ctrl+C")
    print("═" * 56 + "\n")
    os.system("python web/app.py")


def start_cli():
    print("\n" + "═" * 56)
    print("  ✦  LinguaCode — NL Compiler v3.0")
    print("═" * 56)
    print("  Mode    : CLI")
    print("  Flags   : --lang python|c|js|java")
    print("            --ast   (show AST tree)")
    print("            --ir    (show IR/TAC)")
    print("            --opt   (show optimizer report)")
    print("═" * 56 + "\n")
    os.system("python main.py --ast --ir --opt")


def run_demo():
    print("\n" + "═" * 56)
    print("  ✦  LinguaCode — Automated Demo")
    print("═" * 56 + "\n")
    os.system("python demo.py")


def run_tests():
    print("\n" + "═" * 56)
    print("  ✦  LinguaCode — Test Suite")
    print("═" * 56 + "\n")
    result = subprocess.run(
        ["python", "-m", "pytest", "tests/", "-v", "--tb=short"],
        capture_output=False
    )
    sys.exit(result.returncode)


def main():
    parser = argparse.ArgumentParser(
        description="LinguaCode NL Compiler — Launcher"
    )
    parser.add_argument("--cli",  action="store_true", help="Start CLI mode")
    parser.add_argument("--demo", action="store_true", help="Run automated demo")
    parser.add_argument("--test", action="store_true", help="Run test suite")
    args = parser.parse_args()

    if args.cli:
        start_cli()
    elif args.demo:
        run_demo()
    elif args.test:
        run_tests()
    else:
        start_web()


if __name__ == "__main__":
    main()