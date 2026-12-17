# Part C adaptation
**What broke:** capacity was 40; one payment covered one round; turns could not be exchanged; leaving recorded no money or obligation.

**What changed:** `src/adaptation.py` extends the base class, using the same hash table and linked queue.

| Operation | How | Cost (m members, r rounds) |
|---|---|---|
| 60 members | capacity = 60 | O(1) |
| Arrears | plan, check all, then record | O(r), plus duplicate checks |
| Swap | exchange two node values | O(m) |
| Pay a fine | mark paid, add to reserve | O(payments in round) |
| Leave | settle, record, unlink, delete | O(m + r) |

**Arrears duplicates:** the key includes the target round. Sending the same amount again with a later target counts as a new payment.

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

**Cash trace of the 10,500 (nothing is created):**
| Step | Pot fund | Reserve | Cash held |
|---|---|---|---|
| Round 1 paid by all (40,000), D's fine paid | 40,000 | 500 | 40,500 |
| Round 1 pot paid out to A | 0 | 500 | 500 |
| B pays round 2 in advance (not paid out) | 10,000 | 500 | 10,500 |
| B leaves: his own 10,000 moves to the reserve | 0 | 10,500 | 10,500 |
| Refund paid = min(20,000, 10,500) = 10,500 | 0 | 0 | 0 |

The extra 10,000 is B's own round 2 contribution. It was never distributed, so it is still cash in hand. A refund can never exceed the cash actually held. If both of B's contributions were already distributed (the 500 / 19,500 case above), nothing of his is left to move and the refund is capped at the 500 already in the reserve.

**Cash identity (checked by the tests after every operation):** pot fund + reserve = contributions accepted + fines paid - pots paid out - refunds paid. It is never negative, and distributed contributions appear in neither term on the left.

**Membership:**
- A cycle needs at least 12 members to pay its first pot. If departures later take it below 12, the cycle is allowed to finish (exceptional rule). Tests lower `min_members` to use small groups.

**Not implemented:** paying off liabilities or collecting debts later. Until then, later pots are smaller by one share.

**Tests:** `tests/test_adaptation.py`, including `RefundAccounting`: independent cash ledger, refund never above cash held, reserve never negative, liabilities and debts kept, distributed money never counted, 200 random sequences. **Measurements:** README; n = 40,000 is 1,000 times the baseline of 40.
