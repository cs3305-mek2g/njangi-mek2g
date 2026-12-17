# Data sources
**The data is SYNTHETIC.** It was not collected from any real group. The student reports that the lecturer explicitly authorised synthetic data.

- Made by `data/generate.py` (AI-written, no randomness). Codes M001 to M020 are fictional.
- 85 valid rows: 20 members, rounds 1 to 3 complete, round 4 partly paid. Includes partial and late payments, cash and momo.
- Deliberately invalid rows: line 87 duplicate, 88 missing amount, 89 negative amount, 90 impossible date, 91 unknown method, 92 overpayment. These are test input, not transactions.
