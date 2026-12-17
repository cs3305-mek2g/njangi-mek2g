"""Same codes, same payments, same rules for both designs."""
import time
from datetime import date, timedelta

from naive import Naive
from njangi import DUE, Njangi

DAY = date(2026, 1, 9)


def timed(action, items):
    """Average microseconds per item."""
    start = time.perf_counter()
    for item in items:
        action(item)
    return (time.perf_counter() - start) / len(items) * 1e6


def run(n):
    ours, naive = Njangi(), Naive()
    ours.capacity = max(n, 40)  # limit lifted for measurement only
    codes = ["M%06d" % i for i in range(n)]

    def build_naive(i):
        naive.add(codes[i], i)
        naive.pay(codes[i], 1, DAY, DUE, "cash")

    def build_ours(i):
        ours.add_member(codes[i])
        ours.pay(codes[i], 1, DAY, DUE, "cash")

    rows = [("build, per member", timed(build_naive, range(n)),
             timed(build_ours, range(n)))]
    keys = [codes[(i * 7919) % n] for i in range(200)]
    payments = [(keys[i % 200], DAY - timedelta(days=i)) for i in range(1000)]
    rows.append(("lookup", timed(lambda k: naive.paid(k, 1), keys * 5),
                 timed(lambda k: ours.paid(k, 1), keys * 5)))
    rows.append(("record", timed(lambda p: naive.pay(p[0], 2, p[1], 1, "cash"), payments),
                 timed(lambda p: ours.pay(p[0], 2, p[1], 1, "cash"), payments)))
    rows.append(("next beneficiary", timed(lambda _: naive.beneficiary(), range(5)),
                 timed(lambda _: ours.next_beneficiary(), range(1000))))
    rows.append(("check all paid", timed(lambda _: naive.all_paid(1), range(20)),
                 timed(lambda _: ours.all_paid(1), range(20))))
    for name, slow, fast in rows:
        print("| %d | %s | %.2f | %.2f |" % (n, name, slow, fast), flush=True)


if __name__ == "__main__":
    print("| n | operation | naive (µs) | ours (µs) |\n|---|---|---|---|")
    for size in (40, 400, 4000, 40000):
        run(size)
