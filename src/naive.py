"""The intern's design: alphabetical array, full scans, re-sort to pick.
It applies the same payment rules as ours, so the comparison is fair."""
from njangi import DUE, METHODS


class Naive:
    def __init__(self):
        self.rows = []  # [code, turn, rounds], alphabetical

    def add(self, code, turn):
        i = len(self.rows)
        while i > 0 and self.rows[i - 1][0] > code:
            i -= 1
        if i > 0 and self.rows[i - 1][0] == code:
            raise ValueError("member already exists")
        self.rows.insert(i, [code, turn, []])

    def find(self, code):
        found = None
        for row in self.rows:  # full scan
            if row[0] == code:
                found = row
        return found

    def paid(self, code, round_no):
        rounds = self.find(code)[2]
        return rounds[round_no - 1][0] if round_no <= len(rounds) else 0

    def pay(self, code, round_no, day, amount, method):
        row = self.find(code)
        if row is None or amount <= 0 or method not in METHODS:
            raise ValueError("invalid payment")
        rounds, payment = row[2], (day, amount, method)
        while len(rounds) < round_no:
            rounds.append([0, []])
        record = rounds[round_no - 1]
        if payment in record[1] or record[0] + amount > DUE:
            raise ValueError("duplicate or overpayment")
        record[0] += amount
        record[1].append(payment)

    def all_paid(self, round_no):
        for row in self.rows:
            if len(row[2]) < round_no or row[2][round_no - 1][0] < DUE:
                return False
        return True

    def beneficiary(self):
        return merge_sort(self.rows)[0][0]


def merge_sort(rows):
    if len(rows) < 2:
        return rows
    mid = len(rows) // 2
    a, b = merge_sort(rows[:mid]), merge_sort(rows[mid:])
    out, i, j = [], 0, 0
    while i < len(a) and j < len(b):
        if a[i][1] <= b[j][1]:
            out.append(a[i])
            i += 1
        else:
            out.append(b[j])
            j += 1
    return out + a[i:] + b[j:]
