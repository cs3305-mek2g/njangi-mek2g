# Assumptions (draft, before any code)
No real records yet. Frequencies and values are estimates, to be checked against real data.

1. Group size: 12 to 40 members (given by the case). Capacity: 40.
2. One cycle has as many rounds as members, so each member receives the pot once.
3. Rounds are weekly. Deadline = start date + 7 x (round - 1) days.
4. Contribution is a fixed 10,000 FCFA per member per round, so "paid" is measurable.
5. "Late" means payment date after the deadline. One fine of 500 FCFA per member per round.
6. "Duplicate" means same member, round, date, amount and method. It is rejected.
7. Part payments add up. A total above 10,000 for a round is rejected.
8. A row with a missing or invalid field is rejected and reported, never guessed.
9. Beneficiary order is the joining order. Ties on date keep file order.
10. "Empty" means no members: there is no beneficiary. "Full" means 40 members.

## Operations, most to least frequent (estimate)
Record payment, check who paid, then pick beneficiary (once a round), then join or leave.

## Success indicator
Any "has X paid round r, and when?" is answered without scanning all members.
