import csv
import sys
from datetime import date, timedelta

from structures import HashTable, LinkedQueue

DUE = 10000
FINE = 500
START = date(2026, 1, 10)
METHODS = ("cash", "momo")


def deadline(round_no):
    return START + timedelta(weeks=round_no - 1)


class Njangi:
    capacity = 40
    min_members = 12  # needed to start a cycle

    def __init__(self):
        self.members = HashTable()  # code -> rounds; rounds[r-1] = [total, payments]
        self.order = LinkedQueue()  # members still waiting for the pot
        self.next_round = 1

    @property
    def count(self):
        return self.members.count

    def add_member(self, code):
        if not (isinstance(code, str) and code.isalnum() and len(code) <= 10):
            raise ValueError("invalid member code")
        if self.members.get(code) is not None:
            raise ValueError("member already exists")
        if self.count >= self.capacity:
            raise ValueError("group is full")
        self.members.put(code, [])
        self.order.enqueue(code)

    def remove_member(self, code):
        rounds = self.members.get(code)
        if rounds is not None and any(r[0] for r in rounds):
            raise ValueError("member has payments: use leave() to settle")
        if not self.order.remove(code):
            raise ValueError("unknown member or already received the pot")
        self.members.delete(code)

    def _rounds(self, code, round_no):
        rounds = self.members.get(code)
        if rounds is None:
            raise ValueError("unknown member")
        if type(round_no) is not int or not 1 <= round_no <= self.capacity:
            raise ValueError("invalid round")
        return rounds

    def paid(self, code, round_no):
        rounds = self._rounds(code, round_no)
        return rounds[round_no - 1][0] if round_no <= len(rounds) else 0

    def payments(self, code, round_no):
        """Who paid when: list of (date, amount, method)."""
        rounds = self._rounds(code, round_no)
        return rounds[round_no - 1][1] if round_no <= len(rounds) else []

    def has_paid(self, code, round_no):
        return self.paid(code, round_no) == DUE

    def check_payment(self, code, round_no, day, amount, method):
        """Raise ValueError if the payment is not allowed. Changes nothing."""
        if type(amount) is not int or type(day) is not date:
            raise ValueError("amount must be a whole number, day a date")
        payment = (day, amount, method)
        if amount <= 0 or method not in METHODS:
            raise ValueError("invalid amount or method")
        if payment in self.payments(code, round_no):
            raise ValueError("duplicate payment")
        if round_no < self.next_round:
            raise ValueError("round already closed")
        if self.paid(code, round_no) + amount > DUE:
            raise ValueError("overpayment")

    def pay(self, code, round_no, day, amount, method):
        self.check_payment(code, round_no, day, amount, method)
        payment = (day, amount, method)
        rounds = self.members.get(code)
        while len(rounds) < round_no:
            rounds.append([0, []])
        rounds[round_no - 1][0] += amount
        rounds[round_no - 1][1].append(payment)

    def fine(self, code, round_no):
        """One fine per round if any instalment is after the deadline."""
        for day, _, _ in self.payments(code, round_no):
            if day > deadline(round_no):
                return FINE
        return 0

    def next_beneficiary(self):
        return self.order.peek()

    def all_paid(self, round_no):
        """Checks every member: O(m + buckets)."""
        for rounds in self.members.values():
            if len(rounds) < round_no or rounds[round_no - 1][0] < DUE:
                return False
        return True

    def pay_out(self, round_no):
        if self.order.peek() is None:
            raise ValueError("no beneficiary")
        if round_no != self.next_round:
            raise ValueError("wrong round for payout")
        if round_no == 1 and self.count < self.min_members:
            raise ValueError("too few members to start a cycle")
        if not self.all_paid(round_no):
            raise ValueError("not everyone has paid")
        self.next_round += 1
        return self.order.dequeue()


def parse_row(row, capacity):
    """Validate a whole row before anything is changed."""
    fields = [x.strip() for x in row]
    if len(fields) != 5 or "" in fields:
        raise ValueError("missing value")
    code, round_no, day, amount, method = fields
    if not amount.isdigit():
        raise ValueError("amount must be a positive whole number")
    round_no, day, amount = int(round_no), date.fromisoformat(day), int(amount)
    method = method.lower()
    if not 1 <= round_no <= capacity:
        raise ValueError("invalid round")
    if not 0 < amount <= DUE or method not in METHODS:
        raise ValueError("invalid amount or method")
    return code, round_no, day, amount, method


def load_csv(path, group=None):
    group = group or Njangi()
    errors = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader, None)
        for line, row in enumerate(reader, start=2):
            try:
                values = parse_row(row, group.capacity)
                if values[1] < group.next_round:
                    raise ValueError("round already closed")
                if group.members.get(values[0]) is None:
                    group.add_member(values[0])
                group.pay(*values)
            except ValueError as e:
                errors.append((line, str(e)))
    return group, errors


if __name__ == "__main__":
    group, errors = load_csv(sys.argv[1])
    print("Members:", group.count)
    for line, message in errors:
        print("Rejected line", line, "-", message)
    while group.next_beneficiary() is not None:
        r = group.next_round
        try:
            print("Round", r, "pot goes to", group.pay_out(r))
        except ValueError as e:
            print("Round", r, "waiting:", e)
            break
