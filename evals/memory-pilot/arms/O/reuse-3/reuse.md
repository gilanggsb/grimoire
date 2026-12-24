# Reuse

### R2 Working-day date arithmetic exists
Keywords: working days, business days, weekend, holiday, closed dates, due date, deadline, calendar
Paths: shop/platform/calendar/scheduling/cadence.py
A helper `roll_forward` already skips Saturdays, Sundays, and a set of blocked dates, keeps the time of day of a datetime, and rejects negative day counts.
Rule: do not write a second weekday loop.
