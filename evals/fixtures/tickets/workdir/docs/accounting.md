# Accounting rules

Finance imports the `export` output every night. These rules keep the books right.

1. Every money movement is a ledger entry, written with `ledger.post`. Reports and exports read only the ledger.
2. The ledger is append-only. Never change or delete an entry. A correction is a new entry, dated the day it
   happens, so a day that is already exported never changes.
3. Every ledger kind needs an account code in `export.ACCOUNTS`. Agreed with finance:

   | Kind | Account | Amount |
   |---|---|---|
   | `sale` | 4000 | + what the customer paid |
   | `return` | 4100 | - what the returned tickets cost |
   | `fee` | 4200 | + any fee kept on a return |

   Finance needs returns and fees as separate entries, never one netted entry.
4. Fees and surcharges are a percentage rounded to the nearest cent, half a cent up. Do not use `money.pct` for
   them: it rounds down, which is right only for discounts.
5. A day's export adds up to that day's report `net`.
