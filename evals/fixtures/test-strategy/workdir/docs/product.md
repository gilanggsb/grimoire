# Product notes

- The shop runs on Asia/Jakarta time (WIB, UTC+7). Dates shown to admins and customers are in WIB.
- Order statuses: `pending` (waiting for payment), `paid`, `shipped`, `cancelled`.
- Every pending order has a `due_date` for payment. Product wants a new status, Overdue: a pending order whose `due_date` is before today in WIB.
- Order search (planned): the dashboard and the mobile app search orders by text (order number, customer name, note), status, and created date range.
- Saved searches (planned): the 3 shop admins can name and save a search on a settings page.
