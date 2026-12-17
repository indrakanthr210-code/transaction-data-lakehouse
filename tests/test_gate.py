import unittest
from dataops.gate import gate

class GateTests(unittest.TestCase):
    def test_pass(self):
        self.assertTrue(gate(dict(reconciliation_passed=True,raw_rows=100,accepted_rows=98,rejected_rows=2)))
    def test_reject(self):
        self.assertFalse(gate(dict(reconciliation_passed=True,raw_rows=100,accepted_rows=90,rejected_rows=10)))
    def test_empty(self):
        self.assertFalse(gate(dict(reconciliation_passed=True,raw_rows=0,accepted_rows=0,rejected_rows=0)))
