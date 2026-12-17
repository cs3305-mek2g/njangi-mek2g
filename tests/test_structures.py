import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from structures import HashTable, LinkedQueue


class Structures(unittest.TestCase):
    def test_collisions_delete_resize(self):
        t = HashTable(size=1)
        for i in range(50):
            t.put("k%d" % i, i)
        self.assertEqual(t.get("k37"), 37)
        self.assertTrue(t.delete("k37"))
        self.assertIsNone(t.get("k37"))
        self.assertEqual(t.count, 49)

    def test_queue(self):
        q = LinkedQueue()
        self.assertIsNone(q.dequeue())
        for x in "abcd":
            q.enqueue(x)
        q.swap("a", "c")
        q.remove("d")
        q.enqueue("e")
        self.assertEqual(q.to_list(), ["c", "b", "a", "e"])

    def check(self, q, expected):
        self.assertEqual(q.to_list(), expected)
        self.assertEqual(q.size, len(expected))
        if not expected:
            self.assertIsNone(q.head)
            self.assertIsNone(q.tail)
        else:
            self.assertEqual((q.head.value, q.tail.value), (expected[0], expected[-1]))
            self.assertIsNone(q.tail.next)

    def test_queue_edges(self):
        q = LinkedQueue()
        for x in "abc":
            q.enqueue(x)
        q.remove("a")
        self.check(q, ["b", "c"])
        q.remove("c")
        self.check(q, ["b"])
        self.assertFalse(q.remove("z"))
        self.check(q, ["b"])
        q.swap("b", "b")
        self.check(q, ["b"])
        with self.assertRaises(ValueError):
            q.swap("b", "z")
        self.check(q, ["b"])
        q.remove("b")
        self.check(q, [])
        q.enqueue("d")
        self.check(q, ["d"])
