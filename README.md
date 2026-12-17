Anonymity code: MEK2G.

# Njangi management system
**Problem:** a secretary's notebook leads to disputes about who paid. The system records payments, fines and the beneficiary order.

**Model and assumptions:** docs/HYPOTHESES.md. Diagrams: docs/diagrams/. **Data:** synthetic, see data/SOURCES.md.

## Structures
- **Hash table** (chaining, resizes above load 0.75): member to rounds. Invariant: each key once, in the bucket its hash gives.
- **Linked queue:** beneficiary order. Invariant: head is next; tail.next is empty; removal keeps the others' order.

| Operation | Ours | Alphabetical array |
|---|---|---|
| Find member | O(1) average, O(m) worst | O(m) full scan |
| Record payment | O(1 + k) average, k payments that round | O(m + k) |
| Read next beneficiary | O(1) | O(m log m) re-sort |
| Check everyone paid (needed to pay out) | O(m + buckets) | O(m) |
| Remove, swap | O(m) | O(m) |

## Run (from the project folder, Python 3)
    python3 src/njangi.py data/njangi_payments.csv
    python3 -m unittest discover -s tests -v
    python3 src/benchmark.py

## Measurements (average microseconds per operation)
Both designs get the same member codes, the same payments and the same payment rules (`src/naive.py`).
- **build:** add a member and record one payment; timed for both (codes arrive already in order, the best case for the array).
- **lookup:** amount paid in a round (1,000 calls). **record:** 1,000 new payments into round 2.
- **next beneficiary:** read who is next (naive 5 calls, ours 1,000). **check all paid:** 20 calls.

| n | operation | naive (µs) | ours (µs) |
|---|---|---|---|
| 40 | build, per member | 1.42 | 6.71 |
| 40 | lookup | 0.77 | 0.61 |
| 40 | record | 1.02 | 2.04 |
| 40 | next beneficiary | 20.05 | 0.06 |
| 40 | check all paid | 1.70 | 4.31 |
| 400 | build, per member | 3.38 | 4.86 |
| 400 | lookup | 6.06 | 0.66 |
| 400 | record | 5.85 | 2.29 |
| 400 | next beneficiary | 238.75 | 0.06 |
| 400 | check all paid | 16.35 | 37.10 |
| 4000 | build, per member | 26.63 | 5.40 |
| 4000 | lookup | 57.17 | 1.05 |
| 4000 | record | 56.61 | 2.60 |
| 4000 | next beneficiary | 2982.82 | 0.07 |
| 4000 | check all paid | 199.12 | 422.91 |
| 40000 | build, per member | 496.02 | 10.48 |
| 40000 | lookup | 833.49 | 1.03 |
| 40000 | record | 706.39 | 2.64 |
| 40000 | next beneficiary | 41098.19 | 0.07 |
| 40000 | check all paid | 1987.32 | 5746.07 |

**Results:** at n = 40 the array is faster for building, recording and checking everyone. At every size it is also faster for checking everyone: a plain array walk beats walking hash buckets, although both are linear. From n = 400 the hash table wins on lookup and record, and the queue always wins on reading the next beneficiary. So paying a pot is still O(m) in our design. One run on one machine; timings vary.

## Part C
60 members, all-or-nothing arrears, turn swaps and departure with a pro-rata settlement S = contributions - pot received - unpaid fines. A leaver's undistributed money first moves into the reserve, and a refund never exceeds the reserve; the rest is recorded as a liability, and negative S as a debt. See docs/ADAPTATION.md.

## Limits
Synthetic data, in memory only. The command line loads data and pays complete rounds; Part C operations are shown by the tests. Liabilities and debts are recorded but not later settled (tests prove they are kept and that no refund exceeds the cash held). A cycle needs 12 members to start. A simple array would be enough for one group of 40.
