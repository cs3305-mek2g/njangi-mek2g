import csv
import sys
from datetime import date, timedelta

from structures import HashTable, LinkedQueue

MAX_MEMBERS = 40
DUE = 10000
FINE = 500
START = date(2026, 1, 10)
METHODS = ("cash", "momo")


class Njangi:
    def __init__(self):
        self.members = HashTable()   # name -> list of rounds
        self.order = LinkedQueue()   # members still waiting for the pot
        self.count = 0
        self.next_round = 1

    def add_member(self, name):
        if not name:
            raise ValueError("missing name")
        if self.members.get(name) is not None:
            raise ValueError("member already exists")
        if self.count == MAX_MEMBERS:
            raise ValueError("group is full")
        # index = round - 1; each record is [total_paid, payments]
        self.members.put(name, [[0, []] for _ in range(MAX_MEMBERS)])
        self.order.enqueue(name)
        self.count += 1

    def remove_member(self, name):
        if not self.order.remove(name):
            raise ValueError("unknown member or already received the pot")
        self.members.delete(name)
        self.count -= 1

    def _record(self, name, round_no):
        rounds = self.members.get(name)
        if rounds is None:
            raise ValueError("unknown member")
        if not 1 <= round_no <= MAX_MEMBERS:
            raise ValueError("invalid round")
        return rounds[round_no - 1]

    def pay(self, name, round_no, day, amount, method):
        record = self._record(name, round_no)
        if amount <= 0 or method not in METHODS:
            raise ValueError("invalid amount or method")
        payment = (day, amount, method)
        if payment in record[1]:
            raise ValueError("duplicate payment")
        if record[0] + amount > DUE:
            raise ValueError("overpayment")
        record[0] += amount
        record[1].append(payment)

    def has_paid(self, name, round_no):
        return self._record(name, round_no)[0] == DUE

    def fine(self, name, round_no):
        deadline = START + timedelta(weeks=round_no - 1)
        payments = self._record(name, round_no)[1]
        return FINE if any(p[0] > deadline for p in payments) else 0

    def next_beneficiary(self):
        return self.order.front()

    def pay_out(self, round_no):
        if self.order.front() is None:
            raise ValueError("no beneficiary")
        if round_no != self.next_round:
            raise ValueError("wrong round for payout")
        # every member pays, including those already served
        for bucket in self.members.buckets:
            for name, rounds in bucket:
                if rounds[round_no - 1][0] < DUE:
                    raise ValueError(name + " has not paid")
        self.next_round += 1
        return self.order.dequeue()


def load_csv(path):
    group, errors = Njangi(), []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader, None)
        for line, row in enumerate(reader, start=2):
            try:
                if len(row) != 5 or "" in [x.strip() for x in row]:
                    raise ValueError("missing value")
                name, round_no, day, amount, method = [x.strip() for x in row]
                values = (int(round_no), date.fromisoformat(day),
                          int(amount), method.lower())
                if group.members.get(name) is None:
                    group.add_member(name)
                group.pay(name, *values)
            except ValueError as e:
                errors.append((line, str(e)))
    return group, errors


if __name__ == "__main__":
    group, errors = load_csv(sys.argv[1])
    print("Members:", group.count)
    print("Next beneficiary:", group.next_beneficiary())
    for line, message in errors:
        print("Rejected line", line, "-", message)
