# ✦ LinguaCode — Natural Language Compiler

A production-grade compiler that converts plain English instructions
into executable source code across multiple programming languages.

## What it does

Type: `print factorial of a number`
Get:
```python
def factorial(n):
    if n == 0:
        return 1
    return n * factorial(n - 1)

n = int(input("Enter a number: "))
print(f"Factorial of {n} is {factorial(n)}")
```

## Pipeline (7 stages)

```
English Input
    ↓
[1] Lexer          — tokenizes into tagged words
    ↓
[2] Parser         — extracts Intent (action, type, confidence)
    ↓
[3] Semantic       — validates + type-checks
    ↓
[4] AST Builder    — builds Abstract Syntax Tree
    ↓
[5] IR Generator   — produces 3-address code (TAC)
    ↓
[6] Optimizer      — constant folding + DCE + strength reduction
    ↓
[7] Code Generator — outputs Python / C / JavaScript / Java
```

## Supported Operations

| Operation   | Example Instruction                        |
|-------------|---------------------------------------------|
| Factorial   | print factorial of a number                |
| Fibonacci   | print fibonacci series                     |
| Prime       | check if a number is prime                 |
| Palindrome  | check if string is palindrome              |
| Reverse     | reverse a string                           |
| Sum         | find sum of a list                         |
| Average     | find average of numbers                    |
| Sort        | sort an array                              |
| Max/Min     | find max and min of a list                 |
| Vowels      | count vowels in a string                   |
| Even/Odd    | check if a number is even or odd           |
| Power       | calculate power of a number                |
| Binary      | convert number to binary                   |
| LCM/GCD     | find lcm and gcd of two numbers            |

## Output Languages

| Language   | Built-in | Plugin |
|------------|----------|--------|
| Python     | ✓        |        |
| C          | ✓        |        |
| JavaScript | ✓        |        |
| Java       |          | ✓      |

## Project Structure

```
nl_compiler/
├── run.py                  ← single launcher
├── demo.py                 ← automated demo
├── main.py                 ← CLI entry point
├── compiler.py             ← pipeline orchestrator
│
├── lexer/                  ← Stage 1: tokenization
│   ├── lexer.py
│   └── token_types.py
│
├── parser/                 ← Stage 2: intent extraction
│   └── parser.py
│
├── semantic/               ← Stage 3: validation
│   └── analyzer.py
│
├── ast_nodes/              ← AST node definitions
│   └── nodes.py
│
├── ast_builder/            ← Stage 4: AST construction
│   └── builder.py
│
├── ast_viewer/             ← AST printer + JSON export
│   └── viewer.py
│
├── ir/                     ← Stage 5: IR/TAC generation
│   ├── tac_instruction.py
│   └── tac_generator.py
│
├── optimizer/              ← Stage 6: optimization passes
│   ├── constant_folding.py
│   ├── dead_code.py
│   ├── strength_reduction.py
│   └── optimizer.py
│
├── codegen/                ← Stage 7: code generation
│   ├── python_gen.py
│   ├── c_gen.py
│   └── js_gen.py
│
├── plugins/                ← language plugin system
│   ├── plugin_base.py
│   ├── plugin_registry.py
│   └── lang_java.py
│
├── error_recovery/         ← smart error suggestions
│   └── suggester.py
│
├── templates/              ← code templates
│   ├── python_templates.py
│   ├── c_templates.py
│   └── js_templates.py
│
├── web/                    ← web interface
│   ├── app.py
│   └── templates/
│       └── index.html
│
└── tests/                  ← test suite
    ├── test_phase1.py
    ├── test_phase2.py
    ├── test_phase3.py
    ├── test_phase4.py
    └── test_phase6.py
```

## Setup

```bash
# 1. Clone / download the project
cd nl_compiler

# 2. Install dependencies
pip install flask pytest colorama

# 3. Run (choose one)
python run.py           # Web UI at http://localhost:5000
python run.py --cli     # Terminal CLI
python run.py --demo    # Automated demo
python run.py --test    # Full test suite
```

## Adding a New Language (Plugin)

1. Create `plugins/lang_yourname.py`
2. Inherit `LanguagePlugin`
3. Implement: `language_id`, `language_name`, `file_extension`,
   `version`, `generate()`, `supported_actions()`
4. Restart — it's auto-discovered

```python
from plugins.plugin_base import LanguagePlugin
from parser.parser import Intent

class RustPlugin(LanguagePlugin):
    @property
    def language_id(self):   return "rust"
    @property
    def language_name(self): return "Rust"
    @property
    def file_extension(self):return "rs"
    @property
    def version(self):       return "1.0.0"

    def supported_actions(self):
        return ["factorial", "fibonacci", "prime"]

    def generate(self, intent: Intent) -> str:
        # return rust code string
        ...
```

## Optimization Passes

| Pass               | What it does                          | Example                    |
|--------------------|---------------------------------------|----------------------------|
| Constant Folding   | Evaluates constants at compile time   | `t1 = 2+3` → `t1 = 5`    |
| Dead Code Elim.    | Removes never-used temp variables     | unused `t2` deleted        |
| Strength Reduction | Replaces expensive ops with cheaper   | `x**2` → `x*x`            |

## Team

- Built for: Compiler Design (CD) — Semester 6
- Features: Lexer, Parser, AST, IR/TAC, Optimizer, Codegen, Plugins