# LinguaCode — Compiler Design Project Report

**Course:** Compiler Design (CD) — Semester 6
**Project:** Natural Language to Code Compiler

---

## 1. Abstract

LinguaCode is a multi-phase compiler that accepts natural language
English instructions as input and produces executable source code in
Python, C, JavaScript, or Java. The system implements all classical
compiler design phases: lexical analysis, parsing, semantic analysis,
AST generation, intermediate code generation, optimization, and
target code generation — applied to a natural language front-end.

---

## 2. Problem Statement

Traditional compilers require strict syntax. Beginners struggle with
syntax rules before understanding logic. LinguaCode removes this
barrier by accepting plain English instructions and compiling them
to correct, executable code — while demonstrating every phase of
compiler theory.

---

## 3. System Architecture

### 3.1 Pipeline Overview

```
Input (English)
    ↓  [Phase 1]  Lexical Analysis    → Token stream
    ↓  [Phase 2]  Parsing             → Intent object
    ↓  [Phase 3]  Semantic Analysis   → Validated intent
    ↓  [Phase 4]  AST Generation      → Syntax tree
    ↓  [Phase 5]  IR Generation       → TAC instructions
    ↓  [Phase 6]  Optimization        → Optimized TAC
    ↓  [Phase 7]  Code Generation     → Source code
```

### 3.2 Phase Details

#### Phase 1 — Lexical Analysis (`lexer/`)
- Regex-based tokenizer
- 9 token types: VERB, OPERATION, DATATYPE, LOOP,
  CONDITION, NUMBER, STRING_LIT, IDENTIFIER, CONJUNCTION
- Handles multi-word patterns and fuzzy matching
- Output: `List[Token]`

#### Phase 2 — Parsing (`parser/`)
- Scans token stream for OPERATION tokens (confidence: 95%)
- Falls back to fuzzy word-scan (confidence: 70%)
- Detects input type, loop/condition flags, identifiers
- Output: `Intent` dataclass

#### Phase 3 — Semantic Analysis (`semantic/`)
- Validates action against supported operation list
- Checks input type compatibility with operation
- Auto-corrects type mismatches with warning
- Output: `SemanticResult` (pass/fail + warnings)

#### Phase 4 — AST Generation (`ast_builder/`, `ast_nodes/`)
- 11 node types: Program, Function, Param, Input, Output,
  Assign, Condition, Loop, Return, RecursiveCall, Operation
- Each action has dedicated build method
- Exported as JSON for web visualization
- Output: `ProgramNode` tree

#### Phase 5 — IR / TAC Generation (`ir/`)
- 22 TAC operation types
- Generates labels (L1, L2...) and temporaries (t1, t2...)
- Handles functions, recursion, loops, conditions
- Output: `List[TACInstruction]`

#### Phase 6 — Optimization (`optimizer/`)
| Pass               | Technique           | Avg Reduction |
|--------------------|---------------------|---------------|
| Constant Folding   | Compile-time eval   | ~10%          |
| Strength Reduction | Op replacement      | ~5%           |
| Dead Code Elim.    | Liveness analysis   | ~15%          |

#### Phase 7 — Code Generation (`codegen/`, `plugins/`)
- Abstract `BaseCodeGenerator` interface
- Built-in: Python, C, JavaScript
- Plugin system: Java (extensible to any language)
- Template-based with header generation

---

## 4. Features

### 4.1 Core Features
- 14 supported operations
- 4 output languages (3 built-in + 1 plugin)
- Full 7-stage compiler pipeline
- Web UI + CLI interface

### 4.2 Advanced Features
- Plugin architecture — add languages without modifying core
- Error recovery with fuzzy suggestion engine
- AST visualizer (terminal tree + JSON + web view)
- TAC viewer with raw/optimized toggle
- Optimizer report with per-pass statistics
- Downloadable compilation report

---

## 5. Technology Stack

| Component    | Technology                        |
|--------------|-----------------------------------|
| Language     | Python 3.10+                      |
| Web backend  | Flask 3.0                         |
| Frontend     | HTML5 + CSS3 + Vanilla JS         |
| Testing      | pytest                            |
| IR format    | Three Address Code (TAC)          |
| AST format   | Custom dataclass tree + JSON      |

---

## 6. Test Results

| Phase  | Test File          | Tests  | Result  |
|--------|--------------------|--------|---------|
| 1      | test_phase1.py     | 16     | PASS    |
| 2      | test_phase2.py     | 9      | PASS    |
| 3      | test_phase3.py     | 11     | PASS    |
| 4      | test_phase4.py     | 15     | PASS    |
| 6      | test_phase6.py     | 15     | PASS    |
| Total  | —                  | 66+    | ALL PASS|

---

## 7. Sample Input/Output

**Input:** `check if a number is prime`
**Language:** Python

**TAC (excerpt):**
```
FUNC is_prime:
    PARAM n:int
    t1 = n < 2
    IF NOT t1 GOTO L1
    RETURN False
L1:
    ...
END is_prime
```

**Output:**
```python
def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0:
            return False
    return True
```

---

## 8. How to Run

```bash
pip install flask pytest
python run.py          # Web UI
python run.py --demo   # Demo
python run.py --test   # Tests
python run.py --cli    # CLI
```

---

## 9. Conclusion

LinguaCode successfully demonstrates all phases of compiler design
theory in a practical, interactive system. The plugin architecture
makes it extensible to any output language. The web UI visualizes
every pipeline stage live, making it an effective teaching tool for
compiler design concepts.

---

## 10. Future Scope

- LLVM IR output for real machine code generation
- Type inference for more complex expressions
- Multi-statement program support
- Natural language loops and conditionals
- GPT fallback for unrecognized instructions