import os
import sys
import unittest
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))

from njangi import MAX_MEMBERS, Njangi, load_csv
from structures import HashTable, LinkedQueue

DAY = date(2026, 1, 9)


class Tests(unittest.TestCase):
    def setUp(self):
        self.g = Njangi()
        self.g.add_member("A")
        self.g.add_member("B")

    def test_empty(self):
        self.assertIsNone(Njangi().next_beneficiary())
        with self.assertRaises(ValueError):
            Njangi().pay_out(1)

    def test_full(self):
        for i in range(MAX_MEMBERS - 2):
            self.g.add_member("m%d" % i)
        with self.assertRaises(ValueError):
            self.g.add_member("extra")

    def test_duplicates(self):
        self.g.pay("A", 1, DAY, 5000, "cash")
        with self.assertRaises(ValueError):
            self.g.pay("A", 1, DAY, 5000, "cash")
        with self.assertRaises(ValueError):
            self.g.add_member("A")

    def test_invalid(self):
        for args in (("Z", 1, DAY, 10000, "cash"), ("A", 0, DAY, 10000, "cash"),
                     ("A", 1, DAY, -1, "cash"), ("A", 1, DAY, 20000, "cash")):
            with self.assertRaises(ValueError):
                self.g.pay(*args)

    def test_late_fine(self):
        self.g.pay("A", 1, date(2026, 1, 10), 10000, "cash")
        self.g.pay("B", 1, date(2026, 1, 11), 10000, "momo")
        self.assertEqual(self.g.fine("A", 1), 0)
        self.assertEqual(self.g.fine("B", 1), 500)

    def test_order_and_tie(self):
        with self.assertRaises(ValueError):
            self.g.pay_out(1)
        for name in ("B", "A"):
            self.g.pay(name, 1, DAY, 10000, "cash")
        self.assertEqual(self.g.pay_out(1), "A")
        self.assertEqual(self.g.next_beneficiary(), "B")
        with self.assertRaises(ValueError):
            self.g.pay_out(1)

    def test_structures(self):
        t = HashTable(size=1)
        t.put("a", 1)
        t.put("b", 2)
        self.assertTrue(t.delete("a"))
        self.assertEqual(t.get("b"), 2)
        q = LinkedQueue()
        q.enqueue("a")
        q.enqueue("b")
        q.remove("b")
        q.enqueue("c")
        self.assertEqual([q.dequeue(), q.dequeue(), q.dequeue()], ["a", "c", None])

    def test_fixture_flaws(self):
        g, errors = load_csv(os.path.join(HERE, "fixtures", "synthetic_njangi.csv"))
        self.assertEqual(g.count, 15)
        self.assertEqual(len(errors), 3)


if __name__ == "__main__":
    unittest.main()
