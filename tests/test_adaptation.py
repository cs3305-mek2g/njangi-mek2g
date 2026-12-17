import os
import sys
import unittest
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from adaptation import AdaptedNjangi

DAY = date(2026, 1, 9)


class Adaptation(unittest.TestCase):
    def setUp(self):
        self.g = AdaptedNjangi()
        self.g.min_members = 2  # small group for testing
        for code in "ABCD":
            self.g.add_member(code)

    def test_sixty(self):
        for i in range(56):
            self.g.add_member("m%d" % i)
        with self.assertRaises(ValueError):
            self.g.add_member("extra")

    def test_arrears(self):
        self.g.pay_arrears("A", 3, DAY, 25000, "momo")
        self.assertEqual([self.g.paid("A", r) for r in (1, 2, 3)], [10000, 10000, 5000])
        with self.assertRaises(ValueError):
            self.g.pay_arrears("A", 3, DAY, 25000, "momo")
        with self.assertRaises(ValueError):
            self.g.pay_arrears("A", 3, DAY, 6000, "momo")

    def test_swap(self):
        self.g.swap("A", "C")
        self.assertEqual(self.g.order.to_list(), list("CBAD"))

    def test_leave_before_pot(self):
        self.g.pay_arrears("B", 2, DAY, 20000, "cash")
        self.assertEqual(self.g.leave("B"), (20000, 20000, 0, 0))
        self.assertEqual(self.g.order.to_list(), list("ACD"))

    def test_leave_after_pot(self):
        for code in "ABCD":
            self.g.pay(code, 1, DAY, 10000, "cash")
        self.g.pay_out(1)
        self.assertEqual(self.g.leave("A"), (-30000, 0, 0, 30000))
        self.assertEqual(self.g.departed.get("A")[3], 30000)
        self.assertEqual(self.g.order.to_list(), list("BCD"))

    def test_arrears_is_atomic(self):
        self.g.pay("A", 2, DAY, 5000, "momo")
        # round 1 part is valid, round 2 part (5000, same day) is a duplicate
        with self.assertRaises(ValueError):
            self.g.pay_arrears("A", 2, DAY, 15000, "momo")
        self.assertEqual((self.g.paid("A", 1), self.g.paid("A", 2)), (0, 5000))
        self.assertEqual(self.g.payments("A", 1), [])
        self.assertEqual(self.g.batches.count, 0)

    def test_pro_rata_with_advance(self):
        for code in "ABCD":
            self.g.pay(code, 1, DAY, 10000, "cash")
        self.g.pay_out(1)
        self.g.pay("B", 2, DAY, 10000, "cash")
        self.assertEqual(self.g.settlement("B"), (10000, 10000, 0, 0, 20000))
        self.assertEqual(self.g.settlement("A"), (10000, 0, 40000, 0, -30000))

    def test_fine_is_deducted(self):
        self.g.pay("C", 1, date(2026, 1, 12), 10000, "cash")
        self.assertEqual(self.g.leave("C"), (9500, 9500, 0, 0))
        self.assertEqual(self.g.reserve, 500)

    def test_same_payment_for_different_rounds(self):
        self.g.pay_arrears("A", 1, DAY, 10000, "cash")
        self.g.pay_arrears("A", 2, DAY, 10000, "cash")
        self.assertEqual(self.g.paid("A", 2), 10000)
        for last in (1, 2):
            with self.assertRaises(ValueError):
                self.g.pay_arrears("A", last, DAY, 10000, "cash")
        self.assertEqual(self.g.pot_fund(), 20000)

    def test_paid_fine_not_deducted_again(self):
        self.g.pay("C", 1, date(2026, 1, 12), 10000, "cash")
        self.g.pay_fine("C", 1)
        with self.assertRaises(ValueError):
            self.g.pay_fine("C", 1)
        self.assertEqual(self.g.leave("C"), (10000, 10000, 0, 0))
        self.assertEqual(self.g.reserve, 500)

    def test_insufficient_reserve(self):
        for code in "ABC":
            self.g.pay(code, 1, DAY, 10000, "cash")
        self.g.pay("D", 1, date(2026, 1, 12), 10000, "cash")
        self.g.pay_fine("D", 1)
        self.g.pay_out(1)
        self.g.pay("B", 2, DAY, 10000, "cash")
        self.assertEqual(self.g.leave("B"), (20000, 10500, 9500, 0))
        self.assertEqual((self.g.reserve, self.g.pot_fund()), (0, 0))
        self.g.leave("A")
        self.assertEqual(self.g.departed.get("B")[2], 9500)
        self.assertEqual(self.g.departed.get("A")[3], 30000)
        with self.assertRaises(ValueError):
            self.g.add_member("B")

    def test_distributed_money_is_not_available(self):
        for code in "ABC":
            self.g.pay(code, 1, DAY, 10000, "cash")
        self.g.pay("D", 1, date(2026, 1, 12), 10000, "cash")
        self.g.pay_fine("D", 1)
        self.assertEqual(self.g.pay_out(1), "A")
        self.g.swap("B", "C")  # so B has not had a pot after round 2
        for code in "ABCD":
            self.g.pay(code, 2, DAY, 10000, "cash")
        self.assertEqual(self.g.pay_out(2), "C")
        # both of B's payments are gone; only the 500 fine is left
        self.assertEqual((self.g.pot_fund(), self.g.reserve), (0, 500))
        self.assertEqual(self.g.leave("B"), (20000, 500, 19500, 0))
        self.assertEqual(self.g.reserve, 0)
        self.assertEqual(self.g.leave("A"), (-20000, 0, 0, 20000))
        self.assertEqual(self.g.reserve, 0)
        self.assertEqual(self.g.departed.get("B")[2], 19500)
        self.assertEqual(self.g.departed.get("A")[3], 20000)


class Ledger:
    """Independent cash book. It records real money in and out from what the
    operations return, and never reads reserve or pot_fund to compute totals."""

    def __init__(self, group):
        self.g = group
        self.cash_in = 0   # contributions accepted + fines paid
        self.cash_out = 0  # pots paid out + refunds paid
        self.refunds_paid = 0

    def pay(self, code, rnd, day, amount, method):
        self.g.pay(code, rnd, day, amount, method)
        self.cash_in += amount

    def pay_arrears(self, code, last, day, amount, method):
        self.g.pay_arrears(code, last, day, amount, method)
        self.cash_in += amount

    def pay_fine(self, code, rnd):
        self.g.pay_fine(code, rnd)
        self.cash_in += 500

    def pay_out(self, rnd):
        pot = self.g.count * 10000
        winner = self.g.pay_out(rnd)
        self.cash_out += pot
        return winner

    def leave(self, code):
        record = self.g.leave(code)
        self.cash_out += record[1]
        self.refunds_paid += record[1]
        return record

    def check(self, test):
        cash_on_hand = self.cash_in - self.cash_out
        # distributed money is gone: only undistributed money and the reserve remain
        test.assertEqual(self.g.pot_fund() + self.g.reserve, cash_on_hand)
        test.assertGreaterEqual(self.g.reserve, 0)
        test.assertGreaterEqual(cash_on_hand, 0)


class RefundAccounting(unittest.TestCase):
    def setUp(self):
        self.g = AdaptedNjangi()
        self.g.min_members = 2
        for code in "ABCD":
            self.g.add_member(code)
        self.L = Ledger(self.g)

    def both_rounds_distributed(self):
        """B pays rounds 1 and 2, both pots are paid out, B has no pot yet.
        D was late in round 1 and paid the 500 fine: reserve = 500."""
        L = self.L
        for code in "ABC":
            L.pay(code, 1, DAY, 10000, "cash")
        L.pay("D", 1, date(2026, 1, 12), 10000, "cash")
        L.pay_fine("D", 1)
        self.assertEqual(L.pay_out(1), "A")
        self.g.swap("B", "C")  # C is served in round 2, B is not
        for code in "ABCD":
            L.pay(code, 2, DAY, 10000, "cash")
        self.assertEqual(L.pay_out(2), "C")
        L.check(self)

    def test_cash_trace_user_scenario(self):
        """B paid 20,000, both pots distributed, B leaves, reserve 500."""
        self.both_rounds_distributed()
        self.assertEqual(self.g.paid("B", 1) + self.g.paid("B", 2), 20000)
        self.assertEqual((self.g.pot_fund(), self.g.reserve), (0, 500))
        record = self.L.leave("B")
        self.assertEqual(record, (20000, 500, 19500, 0))  # paid 500, owed 19,500
        self.assertEqual(self.g.reserve, 0)
        self.assertEqual(self.L.refunds_paid, 500)
        self.L.check(self)

    def test_cash_trace_of_the_10500_example(self):
        """Where the extra 10,000 comes from: B's own round 2 money, which
        was never distributed, moves from the pot fund to the reserve."""
        L = self.L
        for code in "ABC":
            L.pay(code, 1, DAY, 10000, "cash")
        L.pay("D", 1, date(2026, 1, 12), 10000, "cash")
        L.pay_fine("D", 1)
        L.pay_out(1)
        L.pay("B", 2, DAY, 10000, "cash")  # round 2 is NOT paid out
        L.check(self)
        reserve_before, fund_before = self.g.reserve, self.g.pot_fund()
        self.assertEqual((reserve_before, fund_before), (500, 10000))
        self.assertEqual(fund_before, self.g.paid("B", 2))  # all of it is B's own
        cash_on_hand = L.cash_in - L.cash_out
        self.assertEqual(cash_on_hand, 10500)
        record = L.leave("B")
        self.assertEqual(record, (20000, 10500, 9500, 0))
        self.assertEqual(record[1], cash_on_hand)  # never more than cash held
        self.assertEqual(self.g.reserve, 0)
        L.check(self)

    def test_refund_never_exceeds_reserve_and_reserve_never_negative(self):
        self.both_rounds_distributed()
        reserve_before = self.g.reserve
        record = self.L.leave("B")
        self.assertLessEqual(record[1], reserve_before)  # no undistributed money
        self.assertGreaterEqual(self.g.reserve, 0)
        self.assertEqual(record[1] + record[2], record[0])  # paid + owed = entitled

    def test_empty_reserve_pays_nothing(self):
        """No fines at all: reserve 0 and everything distributed."""
        for rnd in (1, 2):
            for code in "ABCD":
                self.L.pay(code, rnd, DAY, 10000, "cash")
            if rnd == 1:
                self.L.pay_out(1)
                self.g.swap("B", "C")  # C is served in round 2, B is not
            else:
                self.assertEqual(self.L.pay_out(2), "C")
        self.assertEqual((self.g.reserve, self.g.pot_fund()), (0, 0))
        record = self.L.leave("B")  # B paid 20,000 and has no pot yet
        self.assertEqual(record, (20000, 0, 20000, 0))
        self.assertEqual(self.g.reserve, 0)
        self.L.check(self)

    def test_unpaid_liabilities_and_debts_stay_recorded(self):
        self.both_rounds_distributed()
        self.assertEqual(self.L.leave("B"), (20000, 500, 19500, 0))
        self.assertEqual(self.L.leave("A"), (-20000, 0, 0, 20000))
        # life goes on: a new round is paid and distributed, then another leaves
        for code in "CD":
            self.L.pay(code, 3, DAY, 10000, "cash")
        self.L.pay_out(3)
        self.L.leave("D")
        self.assertEqual(self.g.departed.get("B"), (20000, 500, 19500, 0))
        self.assertEqual(self.g.departed.get("A"), (-20000, 0, 0, 20000))
        for code in "AB":
            with self.assertRaises(ValueError):
                self.g.add_member(code)  # a record cannot be erased by rejoining
        self.L.check(self)

    def test_randomised_invariants(self):
        """Many random sequences; invariants checked after every operation."""
        import random
        for seed in range(200):
            rnd = random.Random(seed)
            g = AdaptedNjangi()
            g.min_members = 2
            codes = ["m%d" % i for i in range(rnd.randint(3, 8))]
            for c in codes:
                g.add_member(c)
            L = Ledger(g)
            frozen = {}  # records seen so far must never change
            for _ in range(60):
                op = rnd.choice(["pay", "arrears", "fine", "out", "leave", "swap"])
                live = [c for c in codes if g.members.get(c) is not None]
                if not live:
                    break
                c = rnd.choice(live)
                day = date(2026, 1, rnd.choice([9, 12]))
                try:
                    if op == "pay":
                        L.pay(c, g.next_round + rnd.randint(0, 2), day,
                              rnd.choice([2500, 5000, 10000]), rnd.choice(["cash", "momo"]))
                    elif op == "arrears":
                        last = g.next_round + rnd.randint(0, 2)
                        L.pay_arrears(c, last, day, rnd.choice([5000, 10000, 20000, 25000]), "momo")
                    elif op == "fine":
                        L.pay_fine(c, g.next_round)
                    elif op == "out":
                        L.pay_out(g.next_round)
                    elif op == "leave":
                        reserve_before = g.reserve
                        held = g.settlement(c)[1]  # his own undistributed money
                        record = L.leave(c)
                        amount, paid, owed, debt = record
                        self.assertLessEqual(paid, reserve_before + held)
                        self.assertGreaterEqual(owed, 0)
                        self.assertGreaterEqual(debt, 0)
                        if amount > 0:
                            self.assertEqual((paid + owed, debt), (amount, 0))
                        else:
                            self.assertEqual((paid, owed, debt), (0, 0, -amount))
                        frozen[c] = record
                    else:
                        g.swap(c, rnd.choice(live))
                except ValueError:
                    pass  # an invalid operation must change nothing: checked below
                L.check(self)
                for code, record in frozen.items():
                    self.assertEqual(g.departed.get(code), record)
            self.assertLessEqual(L.refunds_paid, L.cash_in)
