"""
tests/test_phase4.py — Tests for all 3 optimization passes
Run: python -m pytest tests/test_phase4.py -v
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import unittest
from ir.tac_instruction  import TACInstruction, TACOp
from optimizer           import (Optimizer, ConstantFolding,
                                  DeadCodeElimination, StrengthReduction)


def make(op, result=None, op1=None, op2=None):
    return TACInstruction(op=op, result=result, op1=op1, op2=op2)


class TestConstantFolding(unittest.TestCase):

    def setUp(self):
        self.pass_ = ConstantFolding()

    def test_folds_addition(self):
        instrs = [make(TACOp.ADD, "t1", "2", "3")]
        out, changes = self.pass_.run(instrs)
        self.assertEqual(changes, 1)
        self.assertEqual(out[0].op1, "5")
        self.assertEqual(out[0].op, TACOp.ASSIGN)

    def test_folds_multiplication(self):
        instrs = [make(TACOp.MUL, "t1", "4", "5")]
        out, changes = self.pass_.run(instrs)
        self.assertEqual(changes, 1)
        self.assertEqual(out[0].op1, "20")

    def test_folds_subtraction(self):
        instrs = [make(TACOp.SUB, "t1", "10", "3")]
        out, changes = self.pass_.run(instrs)
        self.assertEqual(changes, 1)
        self.assertEqual(out[0].op1, "7")

    def test_no_fold_variables(self):
        instrs = [make(TACOp.ADD, "t1", "n", "m")]
        out, changes = self.pass_.run(instrs)
        self.assertEqual(changes, 0)
        self.assertEqual(out[0].op, TACOp.ADD)

    def test_folds_expr_string(self):
        instrs = [make(TACOp.ASSIGN, "t1", "2 + 3")]
        out, changes = self.pass_.run(instrs)
        self.assertEqual(changes, 1)
        self.assertEqual(out[0].op1, "5")

    def test_no_fold_divide_by_zero(self):
        instrs = [make(TACOp.DIV, "t1", "5", "0")]
        out, changes = self.pass_.run(instrs)
        self.assertEqual(changes, 0)


class TestDeadCodeElimination(unittest.TestCase):

    def setUp(self):
        self.pass_ = DeadCodeElimination()

    def test_removes_unused_temp(self):
        instrs = [
            make(TACOp.ASSIGN, "t1", "5"),       # t1 never used
            make(TACOp.ASSIGN, "n",  "10"),
        ]
        out, changes = self.pass_.run(instrs)
        self.assertEqual(changes, 1)
        results = [i.result for i in out]
        self.assertNotIn("t1", results)

    def test_keeps_used_temp(self):
        instrs = [
            make(TACOp.ASSIGN, "t1", "5"),
            make(TACOp.ASSIGN, "n",  "t1"),      # t1 is used here
        ]
        out, changes = self.pass_.run(instrs)
        self.assertEqual(changes, 0)
        results = [i.result for i in out]
        self.assertIn("t1", results)

    def test_keeps_side_effect_ops(self):
        instrs = [
            make(TACOp.PRINT,  op1="n"),
            make(TACOp.READ,   "t1", "int"),
            make(TACOp.RETURN, op1="0"),
        ]
        out, changes = self.pass_.run(instrs)
        self.assertEqual(changes, 0)
        self.assertEqual(len(out), 3)

    def test_keeps_named_variables(self):
        instrs = [make(TACOp.ASSIGN, "result", "42")]
        out, changes = self.pass_.run(instrs)
        self.assertEqual(changes, 0)   # "result" is not a temp (t1, t2...)


class TestStrengthReduction(unittest.TestCase):

    def setUp(self):
        self.pass_ = StrengthReduction()

    def test_pow2_to_mul(self):
        instrs = [make(TACOp.POW, "t1", "x", "2")]
        out, changes = self.pass_.run(instrs)
        self.assertEqual(changes, 1)
        self.assertEqual(out[0].op, TACOp.MUL)
        self.assertEqual(out[0].op1, "x")
        self.assertEqual(out[0].op2, "x")

    def test_pow1_to_assign(self):
        instrs = [make(TACOp.POW, "t1", "x", "1")]
        out, changes = self.pass_.run(instrs)
        self.assertEqual(changes, 1)
        self.assertEqual(out[0].op1, "x")

    def test_mul_by_1(self):
        instrs = [make(TACOp.MUL, "t1", "n", "1")]
        out, changes = self.pass_.run(instrs)
        self.assertEqual(changes, 1)
        self.assertEqual(out[0].op1, "n")

    def test_mul_by_0(self):
        instrs = [make(TACOp.MUL, "t1", "n", "0")]
        out, changes = self.pass_.run(instrs)
        self.assertEqual(changes, 1)
        self.assertEqual(out[0].op1, "0")

    def test_add_0(self):
        instrs = [make(TACOp.ADD, "t1", "n", "0")]
        out, changes = self.pass_.run(instrs)
        self.assertEqual(changes, 1)
        self.assertEqual(out[0].op1, "n")

    def test_div_by_1(self):
        instrs = [make(TACOp.DIV, "t1", "n", "1")]
        out, changes = self.pass_.run(instrs)
        self.assertEqual(changes, 1)
        self.assertEqual(out[0].op1, "n")

    def test_no_reduce_normal_ops(self):
        instrs = [make(TACOp.ADD, "t1", "n", "m")]
        out, changes = self.pass_.run(instrs)
        self.assertEqual(changes, 0)


class TestFullOptimizer(unittest.TestCase):

    def setUp(self):
        self.optimizer = Optimizer()

    def test_optimizer_runs_all_passes(self):
        instrs = [
            make(TACOp.ADD,    "t1", "2",  "3"),   # fold → t1=5
            make(TACOp.MUL,    "t2", "n",  "1"),   # strength → t2=n
            make(TACOp.ASSIGN, "t3", "99"),         # dead (t3 never used)
            make(TACOp.ASSIGN, "result", "t2"),
            make(TACOp.PRINT,  op1="result"),
        ]
        opt_instrs, report = self.optimizer.optimize(instrs)
        self.assertIsNotNone(report)
        self.assertGreater(len(report.passes), 0)

    def test_report_has_correct_fields(self):
        instrs = [make(TACOp.NOP)]
        _, report = self.optimizer.optimize(instrs)
        self.assertIsNotNone(report.original_count)
        self.assertIsNotNone(report.final_count)
        self.assertIsInstance(report.report(), str)

    def test_optimizer_never_removes_print(self):
        instrs = [
            make(TACOp.PRINT, op1="result"),
            make(TACOp.RETURN, op1="0"),
        ]
        opt_instrs, _ = self.optimizer.optimize(instrs)
        ops = [i.op for i in opt_instrs]
        self.assertIn(TACOp.PRINT,  ops)
        self.assertIn(TACOp.RETURN, ops)

    def test_combined_fold_and_dce(self):
        # t1 = 2+3 → folded to 5, then if t1 unused → eliminated
        instrs = [
            make(TACOp.ADD,    "t1", "2", "3"),
            make(TACOp.ASSIGN, "result", "10"),
            make(TACOp.PRINT,  op1="result"),
        ]
        opt_instrs, report = self.optimizer.optimize(instrs)
        results = [i.result for i in opt_instrs if i.result]
        self.assertNotIn("t1", results)


if __name__ == "__main__":
    unittest.main(verbosity=2)