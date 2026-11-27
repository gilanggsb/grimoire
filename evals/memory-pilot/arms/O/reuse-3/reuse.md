# Reuse

### R2 Working-day date arithmetic exists
Keywords: working days, business days, weekend, holiday, closed dates, due date, deadline, calendar
Paths: shop/platform/calendar/scheduling/business_days.py
A helper `add_business_days` already skips Saturdays, Sundays, and a set of blocked dates, and rejects negative day counts.
Rule: do not write a second weekday loop.
