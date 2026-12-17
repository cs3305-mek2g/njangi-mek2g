# Model and assumptions
Data is synthetic, so frequencies are estimates.

**Entities:** member (code), payment (round, date, amount, method), round, beneficiary queue.

**Operations per round, from the synthetic data (20 members, 4 rounds):**

| Operation | Per round | Basis |
|---|---|---|
| Record payment | 21.25 | 85 valid rows / 4; rounds 1-4: [23, 23, 23, 16] |
| Check who paid (for payout) | 20 | one check per member per payout attempt |
| Pick beneficiary | 1 | one pot per round |
| Join, leave, swap | 0 observed | rare; allowed for, not in the data |

Late instalments: 8 of 85 (9%). Part payments: 23 of 85 (27%). Round 4 is still open. Dispute lookups are not recorded in the data, so they are not counted.

**Success indicator:** "who paid when" is found without scanning all members.

## Assumptions
1. 12 to 40 members at first (the case); 60 after the change (Part C).
2. Weekly rounds, one per member in a cycle. Round r is due on 2026-01-10 + 7(r-1) days.
3. Contribution is 10,000 FCFA per member per round, so "paid" is measurable.
4. Methods are cash or momo.
5. Late: any instalment dated after the deadline. One 500 FCFA fine per late round, kept separate from the contribution.
6. Duplicate: same member, round, date, amount and method. Rejected.
7. Partial payments add up; above 10,000 for a round is rejected.
8. A row with a missing or invalid field is rejected and reported before anything changes.
9. Beneficiary order is joining order, so there are no ties in turn. Equal payment dates keep file order.
10. The pot is paid only when every current member has paid that round.
11. Empty: no members, no beneficiary. Full: 40 (60 adapted).
12. Arrears fill the oldest open rounds up to a target round, all or nothing. A batch is a duplicate if member, target round, date, amount and method all match.
13. Other rules:
- Amounts are positive whole FCFA; codes are 1 to 10 letters or digits; advance payments are allowed up to round 40 (60 adapted). Paid-out rounds are closed.
- A cycle needs at least 12 members to pay its first pot. If departures later take it below 12, the cycle is allowed to finish (exceptional rule). Tests lower `min_members` to use small groups.

## Money rules (simulation: records, not real transfers)
- **Pot fund:** contributions held for rounds not yet paid out. **Reserve:** starts at 0; receives paid fines and, when a member leaves, his money for rounds not yet paid out. Other members' pot money is never used for a refund.
- D = 10,000, P = contributions paid, R = pot received, F = fines not yet paid.
- **Pro rata:** P of the m x D needed for a full pot earns the share P / (m x D) of it, worth exactly P. **Settlement S = P - R - F.** A fine already paid is not in F.
- H = the leaver's own money for rounds not yet paid out. It leaves the pot fund when he leaves.
- First H moves into the reserve. If S > 0: refund paid = min(S, reserve); the rest is recorded as a refund liability.
- S <= 0: a debt of -S is recorded.
- New reserve = old reserve + H - refund paid, so it is never negative. Money already paid out as a pot is in neither fund.
- The record (S, paid, still owed, debt) is kept in a hash table. A departed code cannot rejoin.

## Example (4 members)
D paid round 1 late and paid the 500 fine (reserve 500). A received the 40,000 pot. B then paid round 2 in advance and leaves: P = 20,000, R = 0, F = 0, so S = 20,000. His round 1 money went to A; his round 2 money was never paid out, so H = 10,000 and the reserve becomes 500 + 10,000 = 10,500. Refund paid = 10,500; **liability 9,500**; reserve 0.
Then A leaves: S = 10,000 - 40,000 = -30,000, recorded as **debt 30,000**.

If instead rounds 1 and 2 were both paid out before B left (B not served), H = 0 and the reserve is 500: **B gets 500, liability 19,500**.
