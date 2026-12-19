# box-office

A small command-line tool that sells event tickets. All state lives in one JSON file (`--db`, default `tickets.json`, or `$TICKETS_DB`).

## Conventions

- Money is integer cents in every module. Only `cli.py` formats it, with `money.fmt`.
- Errors print `error: <reason>` to stderr and exit with code 1, and change nothing.
- Every command is listed below with one example. Update the list when you add or change a command.

## Commands

| Command | Example | Prints |
|---|---|---|
| `add-event` | `python3 cli.py add-event E1 --date 2027-01-10 --price 12.35 --seats 50` | `added E1` |
| `cancel-event` | `python3 cli.py cancel-event E1` | `cancelled E1` |
| `book` | `python3 cli.py book E1 4 --date 2027-01-02` | `booked B1 paid 44.46` |
| `show` | `python3 cli.py show B1` | the booking, then `ticket prices 11.12 11.12 11.11 11.11` |
| `events` | `python3 cli.py events` | `E1 2027-01-10 12.35 seats_left 46` per event, then `sold_out` or `cancelled` when set |
| `export` | `python3 cli.py export --date 2027-01-02` | CSV: `date,account,amount,ref`, one row per ledger entry |
| `outbox` | `python3 cli.py outbox` | the receipts sent to customers, one per line: `B1 payment 44.46` |
| `refund` | `python3 cli.py refund B1 1 --date 2027-01-03` | `refund 10.01 fee 1.11` |
| `report` | `python3 cli.py report --date 2027-01-02` | `date`, `sales`, `bookings`, `refunds`, and `net` lines |

Bookings of 4 or more tickets get 10% off the whole booking.

## Checks

```sh
./scripts/check.sh
```
