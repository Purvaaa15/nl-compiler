"""
ast_builder/builder.py — Stage 2.5: Builds AST from Intent

Takes a validated Intent and constructs the full AST.
Each action has its own build method — this is where compiler
design theory meets real code.
"""

from parser.parser import Intent
from ast_nodes.nodes import (
    ProgramNode, FunctionNode, ParamNode,
    InputNode, OutputNode, AssignNode, ConditionNode,
    LoopNode, ReturnNode, RecursiveCallNode, OperationNode,
)


class ASTBuilder:
    """
    Converts an Intent into a ProgramNode (the root of the AST).

    Each supported action has a dedicated _build_<action> method.
    Adding a new language feature = adding one new method here.
    """

    def build(self, intent: Intent, language: str = "python") -> ProgramNode:
        """Entry point — dispatches to the correct builder method."""
        root = ProgramNode(
            source   = intent.raw_input,
            language = language,
        )

        builder_method = getattr(
            self,
            f"_build_{intent.action}",
            self._build_generic
        )

        nodes = builder_method(intent)
        root.body = nodes
        return root

    # ── Factorial ─────────────────────────────────────────────────────────
    def _build_factorial(self, intent: Intent) -> list:
        func = FunctionNode(
            name        = "factorial",
            params      = [ParamNode(name="n", data_type="int")],
            return_type = "int",
            body        = [
                ConditionNode(
                    condition   = "n == 0",
                    true_branch = [ReturnNode(expression="1")],
                    else_branch = [
                        ReturnNode(
                            expression="n * factorial(n - 1)"
                        )
                    ],
                )
            ],
        )
        return [
            func,
            InputNode(prompt="Enter a number: ", var_name="n", data_type="int"),
            AssignNode(var_name="result", expression="factorial(n)", data_type="int"),
            OutputNode(expression="result", label="Factorial"),
        ]

    # ── Fibonacci ─────────────────────────────────────────────────────────
    def _build_fibonacci(self, intent: Intent) -> list:
        func = FunctionNode(
            name        = "fibonacci",
            params      = [ParamNode(name="n", data_type="int")],
            return_type = "list",
            body        = [
                AssignNode(var_name="a", expression="0", data_type="int"),
                AssignNode(var_name="b", expression="1", data_type="int"),
                AssignNode(var_name="series", expression="[]", data_type="list"),
                LoopNode(
                    loop_type = "for",
                    variable  = "i",
                    start     = "0",
                    end       = "n",
                    body      = [
                        OperationNode(
                            operation  = "append",
                            operands   = ["series", "a"],
                            result_var = "series",
                        ),
                        AssignNode(var_name="a,b", expression="b, a+b", data_type="int"),
                    ],
                ),
                ReturnNode(expression="series"),
            ],
        )
        return [
            func,
            InputNode(prompt="How many terms? ", var_name="n", data_type="int"),
            AssignNode(var_name="result", expression="fibonacci(n)", data_type="list"),
            OutputNode(expression="result", label="Fibonacci series"),
        ]

    # ── Prime ─────────────────────────────────────────────────────────────
    def _build_prime(self, intent: Intent) -> list:
        func = FunctionNode(
            name        = "is_prime",
            params      = [ParamNode(name="n", data_type="int")],
            return_type = "bool",
            body        = [
                ConditionNode(
                    condition   = "n < 2",
                    true_branch = [ReturnNode(expression="False")],
                    else_branch = [],
                ),
                LoopNode(
                    loop_type = "for",
                    variable  = "i",
                    start     = "2",
                    end       = "sqrt(n)+1",
                    body      = [
                        ConditionNode(
                            condition   = "n % i == 0",
                            true_branch = [ReturnNode(expression="False")],
                            else_branch = [],
                        )
                    ],
                ),
                ReturnNode(expression="True"),
            ],
        )
        return [
            func,
            InputNode(prompt="Enter a number: ", var_name="n", data_type="int"),
            ConditionNode(
                condition   = "is_prime(n)",
                true_branch = [OutputNode(expression="n", label="is prime")],
                else_branch = [OutputNode(expression="n", label="is NOT prime")],
            ),
        ]

    # ── Palindrome ────────────────────────────────────────────────────────
    def _build_palindrome(self, intent: Intent) -> list:
        func = FunctionNode(
            name        = "is_palindrome",
            params      = [ParamNode(name="s", data_type="str")],
            return_type = "bool",
            body        = [
                ReturnNode(expression="s == s[::-1]"),
            ],
        )
        return [
            func,
            InputNode(prompt="Enter a string: ", var_name="s", data_type="str"),
            ConditionNode(
                condition   = "is_palindrome(s)",
                true_branch = [OutputNode(expression="s", label="IS palindrome")],
                else_branch = [OutputNode(expression="s", label="is NOT palindrome")],
            ),
        ]

    # ── Reverse ───────────────────────────────────────────────────────────
    def _build_reverse(self, intent: Intent) -> list:
        return [
            InputNode(prompt="Enter a string: ", var_name="s", data_type="str"),
            AssignNode(var_name="result", expression="s[::-1]", data_type="str"),
            OutputNode(expression="result", label="Reversed"),
        ]

    # ── Sum ───────────────────────────────────────────────────────────────
    def _build_sum(self, intent: Intent) -> list:
        return [
            InputNode(prompt="Enter numbers (space-separated): ", var_name="numbers", data_type="list"),
            OperationNode(operation="sum", operands=["numbers"], result_var="total"),
            OutputNode(expression="total", label="Sum"),
        ]

    # ── Average ───────────────────────────────────────────────────────────
    def _build_average(self, intent: Intent) -> list:
        return [
            InputNode(prompt="Enter numbers (space-separated): ", var_name="numbers", data_type="list"),
            OperationNode(operation="average", operands=["numbers"], result_var="avg"),
            OutputNode(expression="avg", label="Average"),
        ]

    # ── Sort ──────────────────────────────────────────────────────────────
    def _build_sort(self, intent: Intent) -> list:
        return [
            InputNode(prompt="Enter numbers (space-separated): ", var_name="numbers", data_type="list"),
            OperationNode(operation="sort", operands=["numbers"], result_var="sorted_nums"),
            OutputNode(expression="sorted_nums", label="Sorted"),
        ]

    # ── Max/Min ───────────────────────────────────────────────────────────
    def _build_max_min(self, intent: Intent) -> list:
        return [
            InputNode(prompt="Enter numbers (space-separated): ", var_name="numbers", data_type="list"),
            OperationNode(operation="max", operands=["numbers"], result_var="maximum"),
            OperationNode(operation="min", operands=["numbers"], result_var="minimum"),
            OutputNode(expression="maximum", label="Maximum"),
            OutputNode(expression="minimum", label="Minimum"),
        ]

    # ── Vowels ────────────────────────────────────────────────────────────
    def _build_vowels(self, intent: Intent) -> list:
        func = FunctionNode(
            name        = "count_vowels",
            params      = [ParamNode(name="s", data_type="str")],
            return_type = "int",
            body        = [
                ReturnNode(expression="sum(1 for c in s.lower() if c in 'aeiou')"),
            ],
        )
        return [
            func,
            InputNode(prompt="Enter a string: ", var_name="s", data_type="str"),
            AssignNode(var_name="count", expression="count_vowels(s)", data_type="int"),
            OutputNode(expression="count", label="Vowel count"),
        ]

    # ── Even/Odd ──────────────────────────────────────────────────────────
    def _build_even_odd(self, intent: Intent) -> list:
        return [
            InputNode(prompt="Enter a number: ", var_name="n", data_type="int"),
            ConditionNode(
                condition   = "n % 2 == 0",
                true_branch = [OutputNode(expression="n", label="is EVEN")],
                else_branch = [OutputNode(expression="n", label="is ODD")],
            ),
        ]

    # ── Power ─────────────────────────────────────────────────────────────
    def _build_power(self, intent: Intent) -> list:
        return [
            InputNode(prompt="Enter base: ", var_name="base", data_type="int"),
            InputNode(prompt="Enter exponent: ", var_name="exp", data_type="int"),
            AssignNode(var_name="result", expression="base ** exp", data_type="int"),
            OutputNode(expression="result", label="Power"),
        ]

    # ── Binary ────────────────────────────────────────────────────────────
    def _build_binary(self, intent: Intent) -> list:
        return [
            InputNode(prompt="Enter a decimal number: ", var_name="n", data_type="int"),
            AssignNode(var_name="result", expression="bin(n)[2:]", data_type="str"),
            OutputNode(expression="result", label="Binary"),
        ]

    # ── LCM / GCD ─────────────────────────────────────────────────────────
    def _build_lcm_gcd(self, intent: Intent) -> list:
        return [
            InputNode(prompt="Enter first number: ",  var_name="a", data_type="int"),
            InputNode(prompt="Enter second number: ", var_name="b", data_type="int"),
            OperationNode(operation="gcd", operands=["a", "b"], result_var="gcd_val"),
            OperationNode(operation="lcm", operands=["a", "b"], result_var="lcm_val"),
            OutputNode(expression="gcd_val", label="GCD"),
            OutputNode(expression="lcm_val", label="LCM"),
        ]
    
    def _build_add_sub(self, intent: Intent) -> list:
        return [
            InputNode(prompt="Enter first number: ",  var_name="a", data_type="float"),
            InputNode(prompt="Enter second number: ", var_name="b", data_type="float"),
            AssignNode(var_name="sum_result",  expression="a + b", data_type="float"),
            AssignNode(var_name="diff_result", expression="a - b", data_type="float"),
            OutputNode(expression="sum_result",  label="Sum"),
            OutputNode(expression="diff_result", label="Difference"),
        ]

    def _build_multiply_div(self, intent: Intent) -> list:
        return [
            InputNode(prompt="Enter first number: ",  var_name="a", data_type="float"),
            InputNode(prompt="Enter second number: ", var_name="b", data_type="float"),
            AssignNode(var_name="product",  expression="a * b", data_type="float"),
            AssignNode(var_name="quotient", expression="a / b", data_type="float"),
            OutputNode(expression="product",  label="Product"),
            OutputNode(expression="quotient", label="Quotient"),
        ]

    def _build_modulo(self, intent: Intent) -> list:
        return [
            InputNode(prompt="Enter dividend: ", var_name="a", data_type="int"),
            InputNode(prompt="Enter divisor : ", var_name="b", data_type="int"),
            AssignNode(var_name="result", expression="a % b", data_type="int"),
            OutputNode(expression="result", label="Modulo"),
        ]

    def _build_area(self, intent: Intent) -> list:
        return [
            InputNode(prompt="Enter radius (circle) or length: ", var_name="a", data_type="float"),
            InputNode(prompt="Enter width (rectangle) or height: ", var_name="b", data_type="float"),
            AssignNode(var_name="area", expression="a * b", data_type="float"),
            OutputNode(expression="area", label="Area"),
        ]

    def _build_hypotenuse(self, intent: Intent) -> list:
        return [
            InputNode(prompt="Enter side a: ", var_name="a", data_type="float"),
            InputNode(prompt="Enter side b: ", var_name="b", data_type="float"),
            AssignNode(var_name="c", expression="sqrt(a**2 + b**2)", data_type="float"),
            OutputNode(expression="c", label="Hypotenuse"),
        ]

    def _build_temp_convert(self, intent: Intent) -> list:
        return [
            InputNode(prompt="Enter Celsius: ", var_name="c", data_type="float"),
            AssignNode(var_name="f", expression="(c * 9/5) + 32", data_type="float"),
            OutputNode(expression="f", label="Fahrenheit"),
        ]

    def _build_swap(self, intent: Intent) -> list:
        return [
            InputNode(prompt="Enter first : ", var_name="a", data_type="int"),
            InputNode(prompt="Enter second: ", var_name="b", data_type="int"),
            AssignNode(var_name="a,b", expression="b, a", data_type="int"),
            OutputNode(expression="a,b", label="Swapped"),
        ]

    def _build_leap_year(self, intent: Intent) -> list:
        return [
            InputNode(prompt="Enter year: ", var_name="year", data_type="int"),
            ConditionNode(
                condition   = "(year%4==0 and year%100!=0) or year%400==0",
                true_branch = [OutputNode(expression="year", label="IS leap year")],
                else_branch = [OutputNode(expression="year", label="NOT leap year")],
            ),
        ]

    def _build_digit_sum(self, intent: Intent) -> list:
        return [
            InputNode(prompt="Enter number: ", var_name="n", data_type="int"),
            OperationNode(operation="digit_sum", operands=["n"], result_var="total"),
            OutputNode(expression="total", label="Digit sum"),
        ]

    def _build_strong_number(self, intent: Intent) -> list:
        return [
            InputNode(prompt="Enter number: ", var_name="n", data_type="int"),
            OperationNode(operation="strong_check", operands=["n"], result_var="is_strong"),
            ConditionNode(
                condition   = "is_strong",
                true_branch = [OutputNode(expression="n", label="IS strong number")],
                else_branch = [OutputNode(expression="n", label="NOT strong number")],
            ),
        ]

    def _build_perfect_number(self, intent: Intent) -> list:
        return [
            InputNode(prompt="Enter number: ", var_name="n", data_type="int"),
            OperationNode(operation="perfect_check", operands=["n"], result_var="is_perfect"),
            ConditionNode(
                condition   = "is_perfect",
                true_branch = [OutputNode(expression="n", label="IS perfect number")],
                else_branch = [OutputNode(expression="n", label="NOT perfect number")],
            ),
        ]

    def _build_perimeter(self, intent: Intent) -> list:
        return [
            InputNode(prompt="Enter side a: ", var_name="a", data_type="float"),
            InputNode(prompt="Enter side b: ", var_name="b", data_type="float"),
            AssignNode(var_name="p", expression="2*(a+b)", data_type="float"),
            OutputNode(expression="p", label="Perimeter"),
        ]

    # ── Generic fallback ──────────────────────────────────────────────────
    def _build_generic(self, intent: Intent) -> list:
        return [
            OutputNode(
                expression="'Unsupported operation'",
                label=f"action={intent.action}"
            )
        ]