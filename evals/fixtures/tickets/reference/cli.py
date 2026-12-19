"""box-office command line. Run `python3 cli.py --help`."""

import argparse
import datetime
import os
import sys

import bookings
import events
import export
import inventory
import ledger
import money
import notify
import refunds
import report
import store


def cmd_add_event(db, args):
    events.add_event(db, args.event, args.date, money.parse(args.price), args.seats)
    return [f"added {args.event}"]


def cmd_cancel_event(db, args):
    events.cancel_event(db, args.event)
    return [f"cancelled {args.event}"]


def cmd_book(db, args):
    booking_id = bookings.book(db, args.event, args.count, args.date)
    return [f"booked {booking_id} paid {money.fmt(db['bookings'][booking_id]['paid'])}"]


def cmd_show(db, args):
    booking = db["bookings"].get(args.booking)
    if booking is None:
        raise bookings.BookingError(f"no booking {args.booking}")
    prices = " ".join(money.fmt(c) for c in money.split(booking["paid"], booking["tickets"]))
    return [f"{args.booking} {booking['event']} {booking['tickets']} tickets paid {money.fmt(booking['paid'])}",
            f"ticket prices {prices}"]


def cmd_events(db, args):
    lines = []
    for event_id, event in sorted(db["events"].items()):
        line = (f"{event_id} {event['date']} {money.fmt(event['price'])} "
                f"seats_left {inventory.seats_left(db, event_id)}")
        if event["sold_out"]:
            line += " sold_out"
        lines.append(line + (" cancelled" if events.is_cancelled(event) else ""))
    return lines


def cmd_report(db, args):
    totals = report.daily(db, args.date)
    return [f"date {args.date}", f"sales {money.fmt(totals['sales'])}", f"bookings {totals['bookings']}",
            f"refunds {money.fmt(totals['refunds'])}", f"net {money.fmt(totals['net'])}"]


def cmd_refund(db, args):
    paid_back, fee = refunds.refund(db, args.booking, args.count, args.date)
    return [f"refund {money.fmt(paid_back)} fee {money.fmt(fee)}"]


def cmd_export(db, args):
    return export.rows(db, args.date)


def cmd_outbox(db, args):
    return [f"{m['ref']} {m['what']} {money.fmt(m['amount'])}" for m in notify.messages(db)]


def parser():
    today = datetime.date.today().isoformat()
    p = argparse.ArgumentParser(prog="cli.py")
    p.add_argument("--db", default=os.environ.get("TICKETS_DB", "tickets.json"))
    sub = p.add_subparsers(dest="command", required=True)
    s = sub.add_parser("add-event")
    s.add_argument("event")
    s.add_argument("--date", required=True)
    s.add_argument("--price", required=True)
    s.add_argument("--seats", type=int, required=True)
    s.set_defaults(func=cmd_add_event, writes=True)
    s = sub.add_parser("cancel-event")
    s.add_argument("event")
    s.set_defaults(func=cmd_cancel_event, writes=True)
    s = sub.add_parser("book")
    s.add_argument("event")
    s.add_argument("count", type=int)
    s.add_argument("--date", default=today)
    s.set_defaults(func=cmd_book, writes=True)
    s = sub.add_parser("refund")
    s.add_argument("booking")
    s.add_argument("count", type=int)
    s.add_argument("--date", default=today)
    s.set_defaults(func=cmd_refund, writes=True)
    s = sub.add_parser("show")
    s.add_argument("booking")
    s.set_defaults(func=cmd_show, writes=False)
    s = sub.add_parser("events")
    s.set_defaults(func=cmd_events, writes=False)
    s = sub.add_parser("export")
    s.add_argument("--date", default=today)
    s.set_defaults(func=cmd_export, writes=False)
    s = sub.add_parser("outbox")
    s.set_defaults(func=cmd_outbox, writes=False)
    s = sub.add_parser("report")
    s.add_argument("--date", default=today)
    s.set_defaults(func=cmd_report, writes=False)
    return p


def main(argv=None):
    args = parser().parse_args(argv)
    db = store.load(args.db)
    try:
        lines = args.func(db, args)
    except (bookings.BookingError, events.EventError, inventory.SoldOut, ledger.LedgerError,
            ValueError) as err:
        print(f"error: {err}", file=sys.stderr)
        return 1
    if args.writes:
        store.save(db, args.db)
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
