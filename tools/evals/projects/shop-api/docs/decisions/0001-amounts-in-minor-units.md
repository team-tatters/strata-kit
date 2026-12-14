# 0001 — Amounts are integers in minor units

Status: accepted

Money is stored and computed as `money.Amount`, an int64 count of cents. Floating point is never used for money.
Formatting to units happens only at the edge (`Amount.String`).
