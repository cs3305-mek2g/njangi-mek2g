import os
import sys
import unittest
from datetime import date

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
from njangi import Njangi, load_csv

DAY = date(2026, 1, 9)


class Base(unittest.TestCase):
    def setUp(self):
        self.g = Njangi()
        self.g.min_members = 2  # small group for testing
        self.g.add_member("A")
        self.g.add_member("B")

    def test_empty(self):
        with self.assertRaises(ValueError):
            Njangi().pay_out(1)

    def test_full(self):
        for i in range(38):
            self.g.add_member("m%d" % i)
        with self.assertRaises(ValueError):
            self.g.add_member("extra")

    def test_partial_then_complete(self):
        self.g.pay("A", 1, DAY, 4000, "cash")
        self.assertFalse(self.g.has_paid("A", 1))
        self.g.pay("A", 1, DAY, 6000, "momo")
        self.assertTrue(self.g.has_paid("A", 1))

    def test_duplicate_and_invalid(self):
        self.g.pay("A", 1, DAY, 5000, "cash")
        for args in (("A", 1, DAY, 5000, "cash"), ("A", 1, DAY, 9000, "cash"),
                     ("Z", 1, DAY, 100, "cash"), ("A", 0, DAY, 100, "cash"),
                     ("A", 1, DAY, -1, "cash")):
            with self.assertRaises(ValueError):
                self.g.pay(*args)
        self.assertEqual(self.g.paid("A", 1), 5000)

    def test_late_fine(self):
        self.g.pay("A", 1, date(2026, 1, 10), 10000, "cash")
        self.g.pay("B", 1, date(2026, 1, 11), 10000, "cash")
        self.assertEqual((self.g.fine("A", 1), self.g.fine("B", 1)), (0, 500))

    def test_order_with_equal_dates(self):
        for code in "BA":
            self.g.pay(code, 1, DAY, 10000, "cash")
        self.assertEqual(self.g.pay_out(1), "A")
        self.assertEqual(self.g.next_beneficiary(), "B")

    def test_dataset(self):
        g, errors = load_csv(os.path.join(ROOT, "data", "njangi_payments.csv"))
        self.assertEqual(g.count, 20)
        self.assertEqual(len(errors), 6)

    def test_amounts_and_codes(self):
        for amount in (0, -5, 10.5, True):
            with self.assertRaises(ValueError):
                self.g.pay("A", 1, DAY, amount, "cash")
        for code in ("", "a|b", 7):
            with self.assertRaises(ValueError):
                self.g.add_member(code)

    def test_minimum_twelve(self):
        g = Njangi()
        g.add_member("A")
        g.pay("A", 1, DAY, 10000, "cash")
        with self.assertRaises(ValueError):
            g.pay_out(1)

    def test_no_silent_removal(self):
        self.g.pay("A", 1, DAY, 100, "cash")
        with self.assertRaises(ValueError):
            self.g.remove_member("A")
