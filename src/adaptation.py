"""Part C: 60 members, arrears, turn swaps, leaving with a refund."""
from njangi import DUE, FINE, METHODS, Njangi
from structures import HashTable


class AdaptedNjangi(Njangi):
    capacity = 60

    def __init__(self):
        super().__init__()
        self.received = HashTable()  # code -> pot received
        self.batches = HashTable()   # keys of arrears transactions
        self.fines_paid = HashTable()  # "code|round"
        self.departed = HashTable()    # code -> (amount, paid, owed, debt)
        self.reserve = 0  # cash from fines and netted money, never pot money

    def add_member(self, code):
        if self.departed.get(code) is not None:
            raise ValueError("code has a settlement record; use a new code")
        super().add_member(code)

    def pot_fund(self):
        """Cash held for rounds whose pot is not yet paid out."""
        total = 0
        for rounds in self.members.values():
            for r in range(self.next_round - 1, len(rounds)):
                total += rounds[r][0]
        return total

    def pay_fine(self, code, round_no):
        key = "%s|%d" % (code, round_no)
        if not self.fine(code, round_no) or self.fines_paid.get(key):
            raise ValueError("no unpaid fine")
        self.fines_paid.put(key, True)
        self.reserve += FINE

    def pay_out(self, round_no):
        pot = self.count * DUE
        winner = super().pay_out(round_no)
        self.received.put(winner, pot)
        return winner

    def pay_arrears(self, code, last_round, day, amount, method):
        """Fill the oldest open rounds up to last_round. All or nothing."""
        self._rounds(code, last_round)
        if type(amount) is not int or method not in METHODS:
            raise ValueError("invalid amount or method")
        # the target round is part of a batch's identity
        key = "%s|%d|%s|%d|%s" % (code, last_round, day, amount, method)
        if self.batches.get(key):
            raise ValueError("duplicate payment")
        plan, left = [], amount
        for r in range(self.next_round, last_round + 1):
            part = min(left, DUE - self.paid(code, r))
            if part > 0:
                plan.append((r, part))
                left -= part
        if not plan or left != 0:
            raise ValueError("amount is zero, negative or more than owed")
        for r, part in plan:  # check everything first
            self.check_payment(code, r, day, part, method)
        for r, part in plan:  # only then change
            self.pay(code, r, day, part, method)
        self.batches.put(key, True)

    def swap(self, a, b):
        self.order.swap(a, b)

    def settlement(self, code):
        """Pro rata: (completed, advance, received, unpaid fines, amount)."""
        completed = advance = fines = 0
        for r in range(1, len(self._rounds(code, 1)) + 1):
            if r < self.next_round:
                completed += self.paid(code, r)
            else:
                advance += self.paid(code, r)
            if not self.fines_paid.get("%s|%d" % (code, r)):
                fines += self.fine(code, r)
        received = self.received.get(code) or 0
        amount = completed + advance - received - fines
        return completed, advance, received, fines, amount

    def leave(self, code):
        """Record the settlement, move reserve cash, then remove."""
        _, held, _, _, amount = self.settlement(code)
        # 1. his undistributed money moves from the pot fund to the reserve
        self.reserve += held
        # 2. a refund is paid from the reserve only, never more than it holds
        paid = owed = debt = 0
        if amount > 0:
            paid = min(amount, self.reserve)
            owed = amount - paid
        else:
            debt = -amount
        self.reserve -= paid
        record = (amount, paid, owed, debt)
        self.departed.put(code, record)
        self.order.remove(code)  # others keep their relative order
        self.members.delete(code)
        self.received.delete(code)
        return record
