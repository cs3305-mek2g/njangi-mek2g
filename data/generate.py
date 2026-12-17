"""Builds the SYNTHETIC dataset (no randomness)."""
import os
from datetime import date, timedelta

rows = []
for r in range(1, 5):
    due = date(2026, 1, 10) + timedelta(weeks=r - 1)
    for i in range(1, 21):
        if r == 4 and i > 14:
            continue  # not yet paid
        day = due + timedelta(days=2 if (i + r) % 9 == 0 else -1)
        method = "momo" if i % 2 else "cash"
        parts = (6000, 4000) if (i + r) % 7 == 0 else (10000,)
        if r == 4 and i == 14:
            parts = (4000,)
        for k, amount in enumerate(parts):
            rows.append("M%03d,%d,%s,%d,%s" % (i, r, day - timedelta(days=1 - k), amount, method)
                        if len(parts) == 2 else "M%03d,%d,%s,%d,%s" % (i, r, day, amount, method))
good = len(rows)
rows += [rows[0], "M002,4,2026-01-31,,momo", "M015,4,2026-01-31,-500,cash",
         "M016,4,2026-13-01,10000,cash", "M017,4,2026-01-31,10000,cheque",
         "M001,1,2026-01-10,5000,cash"]
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "njangi_payments.csv")
with open(path, "w") as f:
    f.write("member,round,date,amount,method\n" + "\n".join(rows) + "\n")
print(good, "valid rows; invalid from line", good + 2)
