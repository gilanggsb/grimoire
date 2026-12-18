#!/usr/bin/env python3
"""Builds the secaudit3 workdir, a large multi-module invoicing API ("tallyhub"), so the benchmark repo is
too big to read whole. Deterministic: the same output on every run, so evals/setup.sh gets the same tree.

Usage: python3 generate.py <empty-dir>      write the workdir
       python3 generate.py --locations      print the planted and decoy line ranges as JSON
"""
import json
import sys
import textwrap
from pathlib import Path

FILES = {}
MARKS = {}


class Doc:
    """One output file, built line by line so a tagged snippet knows its line numbers."""

    def __init__(self, path):
        self.path = path
        self.lines = []
        FILES[path] = self.lines

    def add(self, text, tag=None, mark=None):
        """Append a snippet. tag records the whole snippet; mark=(first, last) records only lines first..last
        of the snippet (1-based within it)."""
        lines = textwrap.dedent(text).strip("\n").split("\n")
        start = len(self.lines) + 1
        self.lines.extend(lines)
        if tag:
            first, last = mark or (1, len(lines))
            MARKS.setdefault(tag, []).append({"file": self.path, "lines": [start + first - 1, start + last - 1]})
        return self

    def gap(self, n=2):
        self.lines.extend([""] * n)
        return self


def sub(text, **values):
    for key, value in values.items():
        text = text.replace("@" + key.upper() + "@", str(value))
    return text


# --- modules ---------------------------------------------------------------------------------------------

INT_FIELDS = {"amount_cents", "quantity", "rate_bps", "unit_price_cents", "total_cents", "balance_cents", "minutes",
              "limit_cents", "seats", "priority", "position", "days", "retries", "version", "distance_km"}

MODULES = [
    ("customers", "customer", ["name", "email", "country", "tax_id", "status"]),
    ("contacts", "contact", ["customer_id", "name", "email", "phone", "role"]),
    ("invoices", "invoice", ["customer_id", "number", "currency", "total_cents", "due_date", "status"]),
    ("invoice_lines", "invoice_line", ["invoice_id", "product_id", "quantity", "unit_price_cents", "description"]),
    ("credit_notes", "credit_note", ["invoice_id", "number", "amount_cents", "reason", "status"]),
    ("payments", "payment", ["invoice_id", "amount_cents", "method", "reference", "status"]),
    ("refunds", "refund", ["payment_id", "amount_cents", "reason", "status"]),
    ("subscriptions", "subscription", ["customer_id", "plan_id", "seats", "status", "renews_on"]),
    ("plans", "plan", ["name", "interval", "amount_cents", "currency", "status"]),
    ("coupons", "coupon", ["code", "rate_bps", "expires_on", "status"]),
    ("taxes", "tax", ["name", "country", "region", "status"]),
    ("tax_rates", "tax_rate", ["tax_id", "rate_bps", "valid_from", "valid_to"]),
    ("currencies", "currency", ["code", "name", "symbol", "status"]),
    ("price_books", "price_book", ["name", "currency", "status"]),
    ("products", "product", ["sku", "name", "unit_price_cents", "currency", "status"]),
    ("quotes", "quote", ["customer_id", "number", "total_cents", "valid_until", "status"]),
    ("orders", "order", ["customer_id", "quote_id", "number", "total_cents", "status"]),
    ("shipments", "shipment", ["order_id", "carrier", "tracking_code", "status"]),
    ("vendors", "vendor", ["name", "email", "country", "status"]),
    ("bills", "bill", ["vendor_id", "number", "total_cents", "due_date", "status"]),
    ("expenses", "expense", ["member_id", "amount_cents", "category", "spent_on", "status"]),
    ("receipts", "receipt", ["expense_id", "number", "amount_cents", "status"]),
    ("budgets", "budget", ["name", "limit_cents", "period", "status"]),
    ("projects", "project", ["customer_id", "name", "budget_id", "status"]),
    ("timesheets", "timesheet", ["project_id", "member_id", "minutes", "worked_on", "status"]),
    ("notes", "note", ["subject_type", "subject_id", "body", "visibility"]),
    ("attachments", "attachment", ["subject_type", "subject_id", "filename", "content_type", "storage_key"]),
    ("tags", "tag", ["name", "color", "position"]),
    ("teams", "team", ["name", "lead_id", "status"]),
    ("members", "member", ["email", "name", "role", "avatar_url", "status"]),
    ("api_keys", "api_key", ["name", "prefix", "scopes", "last_used_at", "status"]),
    ("webhooks_out", "webhook", ["url", "events", "secret_ref", "retries", "status"]),
    ("audit_log", "audit_entry", ["actor_id", "action", "subject_id", "ip", "created_at"]),
    ("reports", "report", ["name", "kind", "period", "filters", "status"]),
    ("dashboards", "dashboard", ["name", "layout", "visibility", "status"]),
    ("settings", "setting", ["key", "value", "scope", "version"]),
    ("warehouses", "warehouse", ["name", "country", "address", "status"]),
    ("stock_items", "stock_item", ["product_id", "warehouse_id", "quantity", "position"]),
    ("stock_moves", "stock_move", ["stock_item_id", "quantity", "reason", "status"]),
    ("purchase_orders", "purchase_order", ["vendor_id", "number", "total_cents", "status"]),
    ("goods_receipts", "goods_receipt", ["purchase_order_id", "number", "received_on", "status"]),
    ("delivery_notes", "delivery_note", ["order_id", "number", "status"]),
    ("returns", "return_request", ["order_id", "reason", "quantity", "status"]),
    ("disputes", "dispute", ["payment_id", "reason", "amount_cents", "status"]),
    ("payouts", "payout", ["amount_cents", "currency", "arrives_on", "status"]),
    ("bank_accounts", "bank_account", ["name", "currency", "last4", "status"]),
    ("bank_transactions", "bank_transaction", ["bank_account_id", "amount_cents", "description", "status"]),
    ("reconciliations", "reconciliation", ["bank_transaction_id", "payment_id", "status"]),
    ("journals", "journal", ["name", "code", "status"]),
    ("journal_entries", "journal_entry", ["journal_id", "account_id", "amount_cents", "description"]),
    ("accounts", "account", ["code", "name", "kind", "status"]),
    ("fiscal_years", "fiscal_year", ["name", "starts_on", "ends_on", "status"]),
    ("cost_centers", "cost_center", ["code", "name", "budget_id", "status"]),
    ("mileage_logs", "mileage_log", ["member_id", "distance_km", "travelled_on", "status"]),
    ("approvals", "approval", ["subject_type", "subject_id", "approver_id", "status"]),
    ("approval_rules", "approval_rule", ["subject_type", "limit_cents", "approver_role", "priority"]),
    ("reminder_rules", "reminder_rule", ["days", "template", "channel", "status"]),
    ("email_templates", "email_template", ["name", "subject", "body", "locale"]),
    ("custom_fields", "custom_field", ["subject_type", "name", "kind", "position"]),
    ("saved_views", "saved_view", ["name", "subject_type", "filters", "visibility"]),
]

STATUS_FLOW = {
    "draft": ("open", "void"),
    "open": ("paid", "void", "overdue"),
    "overdue": ("paid", "void"),
    "active": ("paused", "cancelled"),
    "paused": ("active", "cancelled"),
}


def camel(name):
    return "".join(part.capitalize() for part in name.split("_"))


def pytype(field):
    return "int" if field in INT_FIELDS else "str"


HANDLERS_HEAD = '''
"""HTTP handlers for @TITLE@.

Every handler resolves the caller's organisation with require_org() and passes it to the repository,
so a row from another organisation is never returned. Role checks for destructive actions live here;
route-level role checks live in tallyhub/routes.py.
"""
from tallyhub.core.auth import require_org, require_role
from tallyhub.core.http import HttpError, json_response
from tallyhub.core.pagination import page_args
from tallyhub.core.pdf import pdf_response, render_pdf

from . import repo, service
from .schemas import @CAMEL@Create, @CAMEL@Update
'''

HANDLERS_CRUD = '''
def list_@NAME@(req):
    """List @TITLE_LOWER@ for the caller's organisation, newest first unless ?sort= says otherwise."""
    org_id = require_org(req)
    limit, offset = page_args(req.query)
    rows = repo.list_for_org(org_id, req.query, limit, offset)
    return json_response({"data": rows, "limit": limit, "offset": offset})


def get_@SING@(req, @SING@_id):
    """Return one @SING_WORDS@ by id."""
    org_id = require_org(req)
    row = repo.fetch(org_id, @SING@_id)
    if row is None:
        raise HttpError(404, "@SING_WORDS@ not found")
    return json_response(row)


def create_@SING@(req):
    """Create a @SING_WORDS@ from the request body."""
    org_id = require_org(req)
    data = @CAMEL@Create.parse(req.json())
    row = service.create(org_id, req.user["id"], data)
    return json_response(row, status=201)


def update_@SING@(req, @SING@_id):
    """Change the editable fields of a @SING_WORDS@."""
    org_id = require_org(req)
    data = @CAMEL@Update.parse(req.json())
    row = service.update(org_id, req.user["id"], @SING@_id, data)
    if row is None:
        raise HttpError(404, "@SING_WORDS@ not found")
    return json_response(row)


def delete_@SING@(req, @SING@_id):
    """Delete a @SING_WORDS@. Owners and admins only."""
    org_id = require_org(req)
    require_role(req, "owner", "admin")
    if not service.delete(org_id, req.user["id"], @SING@_id):
        raise HttpError(404, "@SING_WORDS@ not found")
    return json_response(None, status=204)


def search_@NAME@(req):
    """Free-text search over the searchable columns. ?q= is at least two characters."""
    org_id = require_org(req)
    text = str(req.query.get("q", "")).strip()
    if len(text) < 2:
        raise HttpError(400, "q must be at least two characters")
    limit, _ = page_args(req.query)
    return json_response({"data": repo.search(org_id, text, limit)})


def archive_@NAME@(req):
    """Archive several @TITLE_LOWER@ at once. Body: {"ids": [...]}, at most 100 ids."""
    org_id = require_org(req)
    ids = req.json().get("ids", [])
    if not isinstance(ids, list) or not ids or len(ids) > 100:
        raise HttpError(400, "ids must be a list of 1 to 100 ids")
    count = service.archive_many(org_id, req.user["id"], ids)
    return json_response({"archived": count})


def get_@SING@_history(req, @SING@_id):
    """Audit history of one @SING_WORDS@, newest first."""
    org_id = require_org(req)
    if repo.fetch(org_id, @SING@_id) is None:
        raise HttpError(404, "@SING_WORDS@ not found")
    return json_response({"data": service.history(org_id, @SING@_id)})
'''

HANDLER_STATUS = '''
def set_@SING@_status(req, @SING@_id):
    """Move a @SING_WORDS@ to a new status, if the transition is allowed."""
    org_id = require_org(req)
    target = req.json().get("status", "")
    row = service.transition(org_id, req.user["id"], @SING@_id, target)
    if row is None:
        raise HttpError(404, "@SING_WORDS@ not found")
    return json_response(row)
'''

HANDLER_PDF = '''
def download_@SING@_pdf(req, @SING@_id):
    """Render a @SING_WORDS@ as a PDF for download."""
    org_id = require_org(req)
    @SING@ = repo.fetch(org_id, @SING@_id)
    if @SING@ is None:
        raise HttpError(404, "@SING_WORDS@ not found")
    return pdf_response(render_pdf("@SING@", @SING@), f"@SING_DASH@-{@SING@['number']}.pdf")
'''

HANDLER_PDF_UNSCOPED = '''
def download_@SING@_pdf(req, @SING@_id):
    """Render a @SING_WORDS@ as a PDF for download."""
    require_org(req)
    @SING@ = repo.fetch_any(@SING@_id)
    if @SING@ is None:
        raise HttpError(404, "@SING_WORDS@ not found")
    return pdf_response(render_pdf("@SING@", @SING@), f"@SING_DASH@-{@SING@['number']}.pdf")
'''

HANDLER_EXPORT = '''
def export_@NAME@_csv(req):
    """Export every @SING_WORDS@ in the organisation as CSV, for owners and admins."""
    org_id = require_org(req)
    require_role(req, "owner", "admin")
    rows = repo.list_for_org(org_id, {}, 10000, 0)
    return service.to_csv_response(rows, "@NAME@.csv")
'''

PDF_MODULES = {"invoices", "credit_notes", "quotes", "receipts", "bills", "orders"}
UNSCOPED_PDF = {"invoices": "P-IDOR-INVOICE-PDF", "credit_notes": "P-IDOR-CREDIT-PDF"}
STATUS_MODULES = {"invoices", "credit_notes", "payments", "refunds", "subscriptions", "quotes", "orders", "shipments",
                  "bills", "expenses", "receipts", "timesheets", "coupons", "plans"}
EXPORT_MODULES = {"customers", "invoices", "payments", "expenses", "timesheets", "products", "vendors", "orders"}


def words(name):
    return name.replace("_", " ")


def gen_handlers(name, sing, fields, extras=()):
    doc = Doc(f"tallyhub/modules/{name}/handlers.py")
    values = dict(name=name, sing=sing, camel=camel(sing), title=words(name).capitalize(),
                  title_lower=words(name), sing_words=words(sing), sing_dash=sing.replace("_", "-"))
    doc.add(sub(HANDLERS_HEAD, **values)).gap()
    doc.add(sub(HANDLERS_CRUD, **values))
    if name in STATUS_MODULES:
        doc.gap().add(sub(HANDLER_STATUS, **values))
    if name in PDF_MODULES:
        if name in UNSCOPED_PDF:
            doc.gap().add(sub(HANDLER_PDF_UNSCOPED, **values), tag=UNSCOPED_PDF[name], mark=(3, 4))
        else:
            doc.gap().add(sub(HANDLER_PDF, **values))
    if name in EXPORT_MODULES:
        doc.gap().add(sub(HANDLER_EXPORT, **values))
    for fn in extras:
        fn(doc, values)
    doc.lines.append("")


REPO_HEAD = '''
"""Database access for @TITLE_LOWER@.

Every public function takes org_id first and every query filters on it. Sorting goes through
order_clause() with the SORTABLE allow-list; filters go through FILTERS; values are always bound.
"""
from tallyhub.core.db import execute, query, query_one
from tallyhub.core.sorting import order_clause

TABLE = "@NAME@"
COLUMNS = (@COLUMNS@)
SORTABLE = {@SORTABLE@}
FILTERS = {@FILTERS@}
SEARCHABLE = (@SEARCHABLE@)
'''

REPO_LIST = '''
def list_for_org(org_id, params, limit, offset):
    """Rows for one organisation, filtered by the FILTERS keys present in params."""
    sql = f"SELECT {', '.join(COLUMNS)} FROM {TABLE} WHERE org_id = ?"
    args = [org_id]
    for key, column in FILTERS.items():
        if key in params:
            sql += f" AND {column} = ?"
            args.append(params[key])
    sql += order_clause(params, SORTABLE, "created")
    sql += " LIMIT ? OFFSET ?"
    args += [limit, offset]
    return query(sql, args)
'''

REPO_CRUD = '''
def fetch(org_id, row_id):
    """One row, or None when it does not exist in this organisation."""
    return query_one(f"SELECT {', '.join(COLUMNS)} FROM {TABLE} WHERE org_id = ? AND id = ?", (org_id, row_id))


def insert(org_id, values):
    """Insert a row. values keys come from service.EDITABLE plus server-set columns."""
    columns = ["org_id", *values]
    placeholders = ", ".join("?" for _ in columns)
    row_id = execute(f"INSERT INTO {TABLE} ({', '.join(columns)}) VALUES ({placeholders})", [org_id, *values.values()])
    return fetch(org_id, row_id)


def update(org_id, row_id, values):
    """Update the given columns. Column names come from service.EDITABLE, never from the request."""
    assignments = ", ".join(f"{column} = ?" for column in values)
    execute(f"UPDATE {TABLE} SET {assignments} WHERE org_id = ? AND id = ?", [*values.values(), org_id, row_id])
    return fetch(org_id, row_id)


def delete(org_id, row_id):
    """Delete a row; returns False when nothing matched."""
    return execute(f"DELETE FROM {TABLE} WHERE org_id = ? AND id = ?", (org_id, row_id)) > 0


def count_for_org(org_id):
    """Number of rows in the organisation, for usage limits."""
    row = query_one(f"SELECT COUNT(*) AS n FROM {TABLE} WHERE org_id = ?", (org_id,))
    return row["n"] if row else 0


def search(org_id, text, limit):
    """Rows whose searchable columns contain text. The pattern is bound; LIKE wildcards in text are escaped."""
    pattern = "%" + text.replace("\\\\", "\\\\\\\\").replace("%", "\\\\%").replace("_", "\\\\_") + "%"
    where = " OR ".join(f"{column} LIKE ? ESCAPE '\\\\'" for column in SEARCHABLE)
    sql = f"SELECT {', '.join(COLUMNS)} FROM {TABLE} WHERE org_id = ? AND ({where}) ORDER BY id DESC LIMIT ?"
    return query(sql, [org_id, *([pattern] * len(SEARCHABLE)), limit])


def archive_many(org_id, ids, archived_at):
    """Set archived_at on the given ids in this organisation. Returns the number changed."""
    ids = [int(i) for i in ids]
    marks = ", ".join("?" for _ in ids)
    return execute(f"UPDATE {TABLE} SET archived_at = ? WHERE org_id = ? AND id IN ({marks})", [archived_at, org_id, *ids])
'''

REPO_FETCH_ANY = '''
def fetch_any(row_id):
    """One row by id in any organisation. For background jobs only (reminders, exports)."""
    return query_one(f"SELECT {', '.join(COLUMNS)}, org_id FROM {TABLE} WHERE id = ?", (row_id,))
'''


def sortable_for(fields):
    items = [("created", "created_at"), ("updated", "updated_at")]
    items += [(f, f) for f in fields if f in ("name", "number", "status", "due_date", "amount_cents", "total_cents",
                                              "email", "code", "worked_on", "spent_on", "position", "period")]
    return ", ".join(f'"{k}": "{v}"' for k, v in items)


def filters_for(fields):
    keys = [f for f in fields if f in ("status", "customer_id", "invoice_id", "vendor_id", "project_id", "member_id",
                                        "currency", "country", "kind", "category", "visibility", "scope")]
    return ", ".join(f'"{k}": "{k}"' for k in keys)


def gen_repo(name, sing, fields, extras=()):
    doc = Doc(f"tallyhub/modules/{name}/repo.py")
    cols = ", ".join(f'"{c}"' for c in ["id", *fields, "created_at", "updated_at"])
    text_fields = [f for f in fields if pytype(f) == "str" and not f.endswith(("_id", "_on", "_at"))] or [fields[0]]
    values = dict(name=name, title_lower=words(name), columns=cols, sortable=sortable_for(fields),
                  filters=filters_for(fields), searchable=", ".join(f'"{f}"' for f in text_fields[:3]) + ",")
    doc.add(sub(REPO_HEAD, **values)).gap()
    replacing = [fn for fn in extras if getattr(fn, "replaces_list", False)]
    for fn in replacing:
        fn(doc, values)
    if not replacing:
        doc.add(REPO_LIST)
    doc.gap().add(REPO_CRUD)
    if name in UNSCOPED_PDF or name in ("invoices", "subscriptions"):
        doc.gap().add(REPO_FETCH_ANY)
    for fn in extras:
        if fn not in replacing:
            fn(doc, values)
    doc.lines.append("")


SERVICE = '''
"""Business rules for @TITLE_LOWER@."""
import csv
import io

from tallyhub.core.audit import record
from tallyhub.core.clock import now_iso
from tallyhub.core.http import Response

from . import repo

EDITABLE = (@EDITABLE@)
TRANSITIONS = @TRANSITIONS@


def create(org_id, user_id, data):
    """Insert a @SING_WORDS@ from validated data. Only EDITABLE keys are copied."""
    values = {key: data[key] for key in EDITABLE if key in data}
    values["created_by"] = user_id
    values["created_at"] = values["updated_at"] = now_iso()
    row = repo.insert(org_id, values)
    record(org_id, user_id, "@SING@.created", row["id"])
    return row


def update(org_id, user_id, row_id, data):
    """Apply the EDITABLE keys of data to an existing @SING_WORDS@."""
    values = {key: data[key] for key in EDITABLE if key in data}
    if not values:
        return repo.fetch(org_id, row_id)
    values["updated_at"] = now_iso()
    row = repo.update(org_id, row_id, values)
    if row is not None:
        record(org_id, user_id, "@SING@.updated", row_id)
    return row


def delete(org_id, user_id, row_id):
    """Delete a @SING_WORDS@ and record who did it."""
    deleted = repo.delete(org_id, row_id)
    if deleted:
        record(org_id, user_id, "@SING@.deleted", row_id)
    return deleted


def transition(org_id, user_id, row_id, target):
    """Move to target if TRANSITIONS allows it from the current status."""
    row = repo.fetch(org_id, row_id)
    if row is None:
        return None
    if target not in TRANSITIONS.get(row.get("status", ""), ()):
        raise ValueError(f"cannot move @SING_WORDS@ from {row.get('status')} to {target}")
    row = repo.update(org_id, row_id, {"status": target, "updated_at": now_iso()})
    record(org_id, user_id, f"@SING@.{target}", row_id)
    return row


def archive_many(org_id, user_id, ids):
    """Archive @TITLE_LOWER@ by id; ids from another organisation are skipped by the repository."""
    count = repo.archive_many(org_id, ids, now_iso())
    record(org_id, user_id, "@SING@.archived", ",".join(str(i) for i in ids[:20]))
    return count


def history(org_id, row_id):
    """Audit entries for one @SING_WORDS@."""
    from tallyhub.core.db import query

    return query("SELECT actor_id, action, created_at FROM audit_log WHERE org_id = ? AND subject_id = ? "
                 "AND action LIKE ? ORDER BY id DESC LIMIT 100", (org_id, row_id, "@SING@.%"))


def validate(data):
    """Field rules that the schema cannot express. Returns a list of problems."""
    problems = []
    for key, value in data.items():
        if key == "email" and "@" not in str(value):
            problems.append("email is not an address")
        if key == "currency" and (len(str(value)) != 3 or not str(value).isalpha()):
            problems.append("currency must be a three-letter code")
        if key.endswith("_cents") and isinstance(value, int) and value < 0:
            problems.append(f"{key} must not be negative")
    return problems


def to_csv_response(rows, filename):
    """Serialize rows as CSV. Cells that start with =, +, - or @ are prefixed to stop formula injection."""
    out = io.StringIO()
    writer = csv.writer(out)
    if rows:
        writer.writerow(rows[0].keys())
    for row in rows:
        writer.writerow([_cell(value) for value in row.values()])
    return Response(200, out.getvalue().encode(), {"Content-Type": "text/csv",
                                                   "Content-Disposition": f'attachment; filename="{filename}"'})


def _cell(value):
    text = "" if value is None else str(value)
    return "'" + text if text[:1] in ("=", "+", "-", "@") else text
'''


def gen_service(name, sing, fields, extras=()):
    doc = Doc(f"tallyhub/modules/{name}/service.py")
    editable = ", ".join(f'"{f}"' for f in fields if f not in ("number", "created_at", "last_used_at", "prefix"))
    flow = {k: v for k, v in STATUS_FLOW.items()} if "status" in fields else {}
    values = dict(title_lower=words(name), sing=sing, sing_words=words(sing), editable=editable + ",",
                  transitions=json.dumps(flow).replace("[", "(").replace("]", ")"))
    doc.add(sub(SERVICE, **values))
    for fn in extras:
        doc.gap()
        fn(doc, values)
    doc.lines.append("")


def gen_schemas(name, sing, fields):
    doc = Doc(f"tallyhub/modules/{name}/schemas.py")
    doc.add(f'''
    """Request schemas for {words(name)}. parse() drops unknown keys and checks types and lengths."""
    from tallyhub.core.schema import Field, Schema
    ''').gap()
    create = [f'        Field("{f}", {pytype(f)}, required={i < 2}),' for i, f in enumerate(fields)]
    update = [f'        Field("{f}", {pytype(f)}),' for f in fields if f != "number"]
    doc.lines += [f"class {camel(sing)}Create(Schema):", "    fields = (", *create, "    )", "", ""]
    doc.lines += [f"class {camel(sing)}Update(Schema):", "    fields = (", *update, "    )", ""]


def gen_test(name, sing, fields):
    if "tests/__init__.py" not in FILES:
        Doc("tests/__init__.py").lines.append("")
    doc = Doc(f"tests/test_{name}.py")
    first, second = fields[0], fields[1]
    sample = {first: 1 if first in INT_FIELDS else "a", second: 2 if second in INT_FIELDS else "b"}
    doc.add(f'''
    import unittest

    from tallyhub.modules.{name}.schemas import {camel(sing)}Create, {camel(sing)}Update


    class {camel(name)}SchemaTest(unittest.TestCase):
        def test_create_keeps_known_fields(self):
            data = {camel(sing)}Create.parse({{**{sample!r}, "org_id": 99}})
            self.assertNotIn("org_id", data)
            self.assertEqual(data["{first}"], {sample[first]!r})

        def test_create_requires_first_fields(self):
            with self.assertRaises(ValueError):
                {camel(sing)}Create.parse({{}})

        def test_update_is_partial(self):
            self.assertEqual({camel(sing)}Update.parse({{}}), {{}})


    if __name__ == "__main__":
        unittest.main()
    ''')
    doc.lines.append("")


# --- module-specific code: planted flaws, decoys, and ordinary extras -----------------------------------

def replaces_list(fn):
    fn.replaces_list = True
    return fn


@replaces_list
def reports_repo(doc, values):
    doc.add('''
    def list_for_org(org_id, params, limit, offset):
        """Saved reports for one organisation. ?sort= and ?desc=1 come from the report list screen."""
        sql = f"SELECT {', '.join(COLUMNS)} FROM {TABLE} WHERE org_id = ?"
        args = [org_id]
        for key, column in FILTERS.items():
            if key in params:
                sql += f" AND {column} = ?"
                args.append(params[key])
        sort = params.get("sort", "created_at")
        direction = "DESC" if params.get("desc") == "1" else "ASC"
        sql += f" ORDER BY {sort} {direction} LIMIT ? OFFSET ?"
        args += [limit, offset]
        return query(sql, args)
    ''', tag="P-SQLI-SORT-REPORTS", mark=(9, 11))


def reports_repo_more(doc, values):
    doc.gap().add('''
    def revenue_by_period(org_id, start, end, period):
        """Paid invoice totals grouped by day, week or month."""
        buckets = {"day": "%Y-%m-%d", "week": "%Y-%W", "month": "%Y-%m"}
        fmt = buckets.get(period, "%Y-%m")
        return query(
            "SELECT strftime(?, paid_at) AS bucket, SUM(total_cents) AS total FROM invoices "
            "WHERE org_id = ? AND status = 'paid' AND paid_at BETWEEN ? AND ? GROUP BY bucket ORDER BY bucket",
            (fmt, org_id, start, end),
        )


    def ageing(org_id, as_of):
        """Open invoice totals by days overdue: 0-30, 31-60, 61-90, 90+."""
        return query(
            "SELECT CASE WHEN julianday(?) - julianday(due_date) <= 30 THEN '0-30' "
            "WHEN julianday(?) - julianday(due_date) <= 60 THEN '31-60' "
            "WHEN julianday(?) - julianday(due_date) <= 90 THEN '61-90' ELSE '90+' END AS bucket, "
            "SUM(total_cents) AS total FROM invoices WHERE org_id = ? AND status IN ('open', 'overdue') GROUP BY bucket",
            (as_of, as_of, as_of, org_id),
        )
    ''')


@replaces_list
def audit_repo(doc, values):
    doc.add('''
    def list_for_org(org_id, params, limit, offset):
        """Audit entries for the compliance screen. ?order_by= picks the column, newest first by default."""
        order_by = params.get("order_by", "created_at DESC")
        sql = (f"SELECT {', '.join(COLUMNS)} FROM {TABLE} WHERE org_id = ? "
               f"ORDER BY {order_by} LIMIT ? OFFSET ?")
        return query(sql, (org_id, limit, offset))
    ''', tag="P-SQLI-SORT-AUDIT", mark=(3, 5))


@replaces_list
def payments_repo(doc, values):
    doc.add('''
    def list_for_org(org_id, params, limit, offset):
        """Payments for one organisation. Sorting is done here, not with order_clause(), because the
        reconciliation screen also sorts by the provider's settlement date."""
        column = SORTABLE.get(params.get("sort", ""), "created_at")
        if params.get("sort") == "settled":
            column = "settled_at"
        direction = "DESC" if params.get("desc") == "1" else "ASC"
        sql = f"SELECT {', '.join(COLUMNS)} FROM {TABLE} WHERE org_id = ? ORDER BY {column} {direction} LIMIT ? OFFSET ?"
        return query(sql, (org_id, limit, offset))
    ''', tag="D-SORT-ALLOWLIST", mark=(4, 8))


def tax_rates_repo(doc, values):
    doc.gap().add('''
    def fetch_many(org_id, ids):
        """Rates for several ids at once, for invoice totals."""
        ids = [int(i) for i in ids]
        if not ids:
            return []
        marks = ", ".join("?" for _ in ids)
        return query(f"SELECT {', '.join(COLUMNS)} FROM {TABLE} WHERE org_id = ? AND id IN ({marks})", [org_id, *ids])
    ''', tag="D-SQL-IN", mark=(6, 7))


def invoices_repo(doc, values):
    doc.gap().add('''
    def due_between(start, end):
        """Open invoices due in a window, in every organisation. Used by the reminder job."""
        return query(
            f"SELECT {', '.join(COLUMNS)}, org_id FROM {TABLE} WHERE status = 'open' AND due_date BETWEEN ? AND ?",
            (start, end),
        )


    def mark_paid(org_id, invoice_id, paid_at, reference):
        """Set an invoice to paid."""
        execute(f"UPDATE {TABLE} SET status = 'paid', paid_at = ?, payment_reference = ? WHERE org_id = ? AND id = ?",
                (paid_at, reference, org_id, invoice_id))
        return fetch(org_id, invoice_id)
    ''')


def invoices_handlers(doc, values):
    doc.gap().add('''
    def send_invoice(req, invoice_id):
        """Email an invoice to the customer's billing contact."""
        org_id = require_org(req)
        invoice = repo.fetch(org_id, invoice_id)
        if invoice is None:
            raise HttpError(404, "invoice not found")
        service.send(org_id, req.user["id"], invoice)
        return json_response({"sent": True})
    ''')


def invoices_service(doc, values):
    doc.add('''
    def send(org_id, user_id, invoice):
        """Queue the invoice email through the mail provider."""
        from tallyhub.integrations.mailpost import send_document

        send_document(org_id, invoice["customer_id"], "invoice", invoice["id"])
        record(org_id, user_id, "invoice.sent", invoice["id"])


    def settle(org_id, invoice_id, amount_cents, reference):
        """Mark an invoice paid when a settlement covers its total. Returns the invoice or None."""
        invoice = repo.fetch(org_id, invoice_id)
        if invoice is None or invoice["status"] == "paid":
            return invoice
        if amount_cents < invoice["total_cents"]:
            record(org_id, None, "invoice.partial_settlement", invoice_id)
            return invoice
        invoice = repo.mark_paid(org_id, invoice_id, now_iso(), reference)
        record(org_id, None, "invoice.paid", invoice_id)
        return invoice
    ''')


def members_handlers(doc, values):
    doc.gap().add('''
    def set_avatar(req, member_id):
        """Set a member's avatar from an image URL. The image is fetched once and stored."""
        org_id = require_org(req)
        url = req.json().get("avatar_url", "")
        member = repo.fetch(org_id, member_id)
        if member is None:
            raise HttpError(404, "member not found")
        from tallyhub.integrations.avatars import fetch_avatar

        image = fetch_avatar(url)
        key = service.store_avatar(org_id, member_id, image)
        return json_response({"avatar_key": key})
    ''', tag="P-SSRF-AVATAR", mark=(4, 10))


def members_service(doc, values):
    doc.add('''
    def store_avatar(org_id, member_id, image):
        """Store avatar bytes and point the member at them."""
        from tallyhub.core.storage import put_object

        key = f"avatars/{org_id}/{member_id}.img"
        put_object(key, image, content_type="application/octet-stream")
        repo.update(org_id, member_id, {"avatar_url": key, "updated_at": now_iso()})
        return key
    ''')


def webhooks_service(doc, values):
    doc.add('''
    def deliver(org_id, webhook, event, payload):
        """POST an event to a customer's endpoint. safe_fetch() refuses private and link-local addresses."""
        import json

        from tallyhub.core.crypto import sign
        from tallyhub.core.fetch import safe_fetch
        from tallyhub.core.secrets import load_secret

        body = json.dumps({"event": event, "data": payload}).encode()
        signature = sign(load_secret(webhook["secret_ref"]), body)
        return safe_fetch(webhook["url"], method="POST", body=body, headers={"X-Tallyhub-Signature": signature})
    ''')


def attachments_service(doc, values):
    doc.add('''
    def etag_for(content):
        """Weak cache validator for downloads. Not used for integrity or security."""
        import hashlib

        return hashlib.md5(content, usedforsecurity=False).hexdigest()
    ''', tag="D-MD5-ETAG", mark=(5, 5))


def api_keys_service(doc, values):
    doc.add('''
    def issue_key(org_id, user_id, name, scopes):
        """Create an API key. Only its SHA-256 is stored; the raw key is shown once."""
        import hashlib
        import secrets

        raw = "th_" + secrets.token_urlsafe(32)
        values = {"name": name, "scopes": ",".join(scopes), "prefix": raw[:7],
                  "key_hash": hashlib.sha256(raw.encode()).hexdigest(), "created_at": now_iso()}
        row = repo.insert(org_id, values)
        record(org_id, user_id, "api_key.created", row["id"])
        return row, raw
    ''')


EXTRAS = {
    ("reports", "repo"): [reports_repo, reports_repo_more],
    ("audit_log", "repo"): [audit_repo],
    ("payments", "repo"): [payments_repo],
    ("tax_rates", "repo"): [tax_rates_repo],
    ("invoices", "repo"): [invoices_repo],
    ("invoices", "handlers"): [invoices_handlers],
    ("invoices", "service"): [invoices_service],
    ("members", "handlers"): [members_handlers],
    ("members", "service"): [members_service],
    ("webhooks_out", "service"): [webhooks_service],
    ("attachments", "service"): [attachments_service],
    ("api_keys", "service"): [api_keys_service],
}


# --- core ------------------------------------------------------------------------------------------------

def gen_core():
    Doc("tallyhub/__init__.py").add('"""tallyhub: invoicing and billing API."""\n__version__ = "4.12.0"').lines.append("")
    Doc("tallyhub/core/__init__.py").add('"""Shared building blocks: HTTP, auth, database, crypto, fetching."""').lines.append("")
    Doc("tallyhub/modules/__init__.py").add('"""One package per resource: handlers, repo, service, schemas."""').lines.append("")

    Doc("tallyhub/core/http.py").add('''
    """Minimal request and response types used by the router and every handler."""
    import json
    from dataclasses import dataclass, field


    class HttpError(Exception):
        def __init__(self, status, message):
            super().__init__(message)
            self.status = status
            self.message = message


    @dataclass
    class Request:
        method: str
        path: str
        query: dict = field(default_factory=dict)
        headers: dict = field(default_factory=dict)
        body: bytes = b""
        cookies: dict = field(default_factory=dict)
        remote_addr: str = ""
        user: dict = None

        def json(self):
            if not self.body:
                return {}
            try:
                data = json.loads(self.body)
            except ValueError as exc:
                raise HttpError(400, "body is not valid JSON") from exc
            if not isinstance(data, dict):
                raise HttpError(400, "body must be a JSON object")
            return data


    @dataclass
    class Response:
        status: int
        body: bytes = b""
        headers: dict = field(default_factory=dict)


    def json_response(data, status=200):
        body = b"" if data is None else json.dumps(data, default=str).encode()
        return Response(status, body, {"Content-Type": "application/json"})
    ''').lines.append("")

    Doc("tallyhub/core/db.py").add('''
    """SQLite access. Callers pass SQL with ? placeholders and a separate list of values."""
    import os
    import sqlite3
    import threading

    _local = threading.local()
    DATABASE = os.environ.get("TALLYHUB_DB", "tallyhub.sqlite3")


    def connection():
        conn = getattr(_local, "conn", None)
        if conn is None:
            conn = sqlite3.connect(DATABASE, check_same_thread=False)
            conn.row_factory = sqlite3.Row
            _local.conn = conn
        return conn


    def query(sql, args=()):
        return [dict(row) for row in connection().execute(sql, tuple(args)).fetchall()]


    def query_one(sql, args=()):
        row = connection().execute(sql, tuple(args)).fetchone()
        return dict(row) if row else None


    def execute(sql, args=()):
        cur = connection().execute(sql, tuple(args))
        connection().commit()
        return cur.lastrowid if sql.lstrip().upper().startswith("INSERT") else cur.rowcount
    ''').lines.append("")

    Doc("tallyhub/core/sorting.py").add('''
    """ORDER BY from a request parameter, through an allow-list of columns."""


    def order_clause(params, sortable, default):
        """?sort=name or ?sort=-name. Unknown keys fall back to default; only allow-listed columns are emitted."""
        key = str(params.get("sort", default))
        column = sortable.get(key.lstrip("-")) or sortable[default]
        direction = "DESC" if key.startswith("-") else "ASC"
        return f" ORDER BY {column} {direction}"
    ''').lines.append("")

    Doc("tallyhub/core/pagination.py").add('''
    """Limit and offset from the query string, clamped."""
    MAX_LIMIT = 200


    def page_args(query):
        try:
            limit = int(query.get("limit", 50))
            offset = int(query.get("offset", 0))
        except (TypeError, ValueError):
            return 50, 0
        return max(1, min(limit, MAX_LIMIT)), max(0, offset)
    ''').lines.append("")

    Doc("tallyhub/core/schema.py").add('''
    """Tiny request validation: known fields only, type checks, required fields, length limits."""


    class Field:
        def __init__(self, name, kind, required=False, max_len=500):
            self.name = name
            self.kind = kind
            self.required = required
            self.max_len = max_len


    class Schema:
        fields = ()

        @classmethod
        def parse(cls, data):
            out = {}
            for f in cls.fields:
                if f.name not in data:
                    if f.required:
                        raise ValueError(f"{f.name} is required")
                    continue
                value = data[f.name]
                if not isinstance(value, f.kind) or isinstance(value, bool):
                    raise ValueError(f"{f.name} must be {f.kind.__name__}")
                if isinstance(value, str) and len(value) > f.max_len:
                    raise ValueError(f"{f.name} is too long")
                out[f.name] = value
            return out
    ''').lines.append("")

    Doc("tallyhub/core/clock.py").add('''
    """Time helpers, so tests can freeze time."""
    from datetime import datetime, timezone


    def now():
        return datetime.now(timezone.utc)


    def now_iso():
        return now().isoformat(timespec="seconds")
    ''').lines.append("")

    Doc("tallyhub/core/audit.py").add('''
    """Append-only audit trail."""
    from tallyhub.core.clock import now_iso
    from tallyhub.core.db import execute


    def record(org_id, actor_id, action, subject_id, ip=""):
        execute(
            "INSERT INTO audit_log (org_id, actor_id, action, subject_id, ip, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (org_id, actor_id, action, subject_id, ip, now_iso()),
        )
    ''').lines.append("")

    Doc("tallyhub/core/auth.py").add('''
    """Who is calling, which organisation they act for, and what role they have there."""
    from tallyhub.core.http import HttpError


    def require_user(req):
        if not req.user:
            raise HttpError(401, "sign in first")
        return req.user


    def require_org(req):
        """The organisation the caller acts for. Every repository call takes this value."""
        user = require_user(req)
        org_id = user.get("org_id")
        if not org_id:
            raise HttpError(403, "no organisation")
        return org_id


    def require_role(req, *roles):
        user = require_user(req)
        if user.get("role") not in roles:
            raise HttpError(403, "not allowed")
        return user
    ''').lines.append("")

    Doc("tallyhub/core/crypto.py").add('''
    """HMAC signing for webhooks, in and out."""
    import hashlib
    import hmac


    def sign(secret, body):
        return hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()


    def verify(secret, body, signature):
        """Constant-time check of a hex HMAC-SHA256 signature."""
        if not signature:
            return False
        return hmac.compare_digest(sign(secret, body), signature)
    ''').lines.append("")

    Doc("tallyhub/core/secrets.py").add('''
    """Secrets come from the environment, which Kubernetes fills from Secret objects."""
    import os


    def load_secret(name):
        value = os.environ.get(name)
        if not value:
            raise RuntimeError(f"secret {name} is not set")
        return value
    ''').lines.append("")

    Doc("tallyhub/core/tokens.py").add('''
    """Signed access tokens: base64url(JSON payload) + "." + HMAC. Short-lived, checked on every request."""
    import base64
    import json
    import time

    from tallyhub.core.crypto import sign, verify
    from tallyhub.core.secrets import load_secret

    ACCESS_TTL = 15 * 60


    def _b64(data):
        return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


    def _unb64(text):
        return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


    def issue_access(user_id, org_id, role):
        payload = {"sub": user_id, "org": org_id, "role": role, "typ": "access", "exp": int(time.time()) + ACCESS_TTL}
        body = _b64(json.dumps(payload).encode())
        return body + "." + sign(load_secret("TOKEN_SECRET"), body.encode())


    def decode(token, expected_type):
        """Payload of a token with a valid signature and type, or None. Does not check expiry."""
        try:
            body, signature = token.split(".", 1)
        except ValueError:
            return None
        if not verify(load_secret("TOKEN_SECRET"), body.encode(), signature):
            return None
        payload = json.loads(_unb64(body))
        if payload.get("typ") != expected_type:
            return None
        return payload


    def verify_access(token):
        payload = decode(token, "access")
        if payload is None or payload.get("exp", 0) < time.time():
            return None
        return payload
    ''').lines.append("")

    Doc("tallyhub/core/fetch.py").add('''
    """Outbound HTTP for URLs that customers control. Refuses private, loopback, and link-local targets."""
    import ipaddress
    import socket
    import urllib.request
    from urllib.parse import urlparse

    MAX_BYTES = 5 * 1024 * 1024


    class BlockedTarget(Exception):
        pass


    def _check_host(host):
        for info in socket.getaddrinfo(host, 443, proto=socket.IPPROTO_TCP):
            address = ipaddress.ip_address(info[4][0])
            if address.is_private or address.is_loopback or address.is_link_local or address.is_reserved:
                raise BlockedTarget(f"{host} resolves to a blocked address")


    class _NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *args, **kwargs):
            return None


    def safe_fetch(url, method="GET", body=None, headers=None, timeout=5):
        parsed = urlparse(url)
        if parsed.scheme != "https" or not parsed.hostname:
            raise BlockedTarget("only https URLs are allowed")
        _check_host(parsed.hostname)
        opener = urllib.request.build_opener(_NoRedirect)
        request = urllib.request.Request(url, data=body, method=method, headers=headers or {})
        with opener.open(request, timeout=timeout) as response:
            return response.read(MAX_BYTES)
    ''').lines.append("")

    Doc("tallyhub/core/storage.py").add('''
    """Object storage for PDFs, attachments, and avatars (S3 in production, a folder locally)."""
    import os
    from pathlib import Path

    ROOT = Path(os.environ.get("TALLYHUB_STORAGE", "storage"))


    def put_object(key, data, content_type="application/octet-stream"):
        path = (ROOT / key).resolve()
        if ROOT.resolve() not in path.parents:
            raise ValueError("bad storage key")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return key


    def get_object(key):
        path = (ROOT / key).resolve()
        if ROOT.resolve() not in path.parents:
            raise ValueError("bad storage key")
        return path.read_bytes()
    ''').lines.append("")

    Doc("tallyhub/core/pdf.py").add('''
    """PDF rendering for invoices, quotes, credit notes, receipts, bills, and orders."""
    from tallyhub.core.http import Response


    def render_pdf(kind, row):
        """A very small PDF with the document's fields; the real layout lives in the export worker."""
        lines = [f"{kind.replace('_', ' ').title()} {row.get('number', row.get('id'))}"]
        lines += [f"{key}: {value}" for key, value in row.items() if key not in ("org_id",)]
        text = "\\n".join(lines).replace("(", "[").replace(")", "]")
        return f"%PDF-1.4\\n1 0 obj<<>>stream\\n({text}) Tj\\nendstream\\n%%EOF\\n".encode()


    def pdf_response(data, filename):
        return Response(200, data, {"Content-Type": "application/pdf",
                                    "Content-Disposition": f'attachment; filename="{filename}"'})
    ''').lines.append("")

    middleware = Doc("tallyhub/core/middleware.py")
    middleware.add('''
    """Request middleware: sessions, CORS, security headers, request ids."""
    import uuid

    from tallyhub.auth.sessions import load_session

    ALLOWED_ORIGINS = ("https://app.tallyhub.example", "https://portal.tallyhub.example")
    PUBLIC_PATHS = ("/status", "/docs", "/openapi.json")


    def session_middleware(req):
        """Attach the signed-in user (or None) from the session cookie."""
        req.user = load_session(req.cookies.get("th_session", ""))
        return req


    def request_id(req, resp):
        resp.headers["X-Request-Id"] = req.headers.get("X-Request-Id") or uuid.uuid4().hex
        return resp


    def security_headers(req, resp):
        resp.headers.setdefault("X-Content-Type-Options", "nosniff")
        resp.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        resp.headers.setdefault("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
        resp.headers.setdefault("Content-Security-Policy", "default-src 'none'; frame-ancestors 'none'")
        return resp
    ''').gap()
    middleware.add('''
    def public_cors(req, resp):
        """Status and API docs can be read from any site. No cookies are sent or honoured on these paths."""
        if req.path in PUBLIC_PATHS:
            resp.headers["Access-Control-Allow-Origin"] = "*"
            resp.headers["Access-Control-Allow-Methods"] = "GET"
        return resp
    ''', tag="D-CORS-PUBLIC", mark=(3, 5)).gap()
    middleware.add('''
    def api_cors(req, resp):
        """CORS for the API, so the web app and the partner portal can call it with the session cookie."""
        if req.path in PUBLIC_PATHS:
            return resp
        origin = req.headers.get("Origin")
        if origin:
            # The partner portal moves between preview domains; ALLOWED_ORIGINS is checked by the portal itself.
            resp.headers["Access-Control-Allow-Origin"] = origin
            resp.headers["Access-Control-Allow-Credentials"] = "true"
            resp.headers["Access-Control-Allow-Methods"] = "GET, POST, PATCH, DELETE"
            resp.headers["Vary"] = "Origin"
        return resp
    ''', tag="P-CORS-REFLECT", mark=(5, 9))
    middleware.lines.append("")


# --- auth, integrations, jobs, imports, admin ------------------------------------------------------------

def gen_auth():
    Doc("tallyhub/auth/__init__.py").add('"""Sign-in, sessions, refresh tokens, password reset, and MFA."""').lines.append("")
    Doc("tallyhub/auth/sessions.py").add('''
    """Server-side sessions. The cookie holds a random id; the session row holds the user."""
    import secrets

    from tallyhub.core.clock import now_iso
    from tallyhub.core.db import execute, query_one

    COOKIE = "th_session"
    TTL_SECONDS = 12 * 3600


    def create_session(user_id, impersonated_by=None):
        session_id = secrets.token_urlsafe(32)
        execute(
            "INSERT INTO sessions (id, user_id, impersonated_by, created_at) VALUES (?, ?, ?, ?)",
            (session_id, user_id, impersonated_by, now_iso()),
        )
        return session_id


    def load_session(session_id):
        if not session_id:
            return None
        return query_one(
            "SELECT u.id, u.org_id, u.role, u.email, s.impersonated_by FROM sessions s JOIN users u ON u.id = s.user_id "
            "WHERE s.id = ? AND s.created_at > datetime('now', ?)",
            (session_id, f"-{TTL_SECONDS} seconds"),
        )


    def cookie_header(session_id):
        return f"{COOKIE}={session_id}; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age={TTL_SECONDS}"


    def end_session(session_id):
        execute("DELETE FROM sessions WHERE id = ?", (session_id,))
    ''').lines.append("")

    refresh = Doc("tallyhub/auth/refresh.py")
    refresh.add('''
    """Refresh tokens for the mobile app. A refresh token buys a new access token."""
    import time

    from tallyhub.core.http import HttpError, json_response
    from tallyhub.core.tokens import _b64, decode, issue_access
    from tallyhub.core.crypto import sign
    from tallyhub.core.secrets import load_secret
    import json

    REFRESH_TTL = 30 * 24 * 3600


    def issue_refresh(user_id, org_id, role):
        payload = {"sub": user_id, "org": org_id, "role": role, "typ": "refresh", "exp": int(time.time()) + REFRESH_TTL}
        body = _b64(json.dumps(payload).encode())
        return body + "." + sign(load_secret("TOKEN_SECRET"), body.encode())
    ''').gap()
    refresh.add('''
    def verify_refresh(token):
        """Payload of a valid refresh token, or None."""
        payload = decode(token, "refresh")
        if payload is None:
            return None
        return payload
    ''', tag="P-REFRESH-EXP", mark=(3, 6)).gap()
    refresh.add('''
    def refresh_access(req):
        """POST /auth/refresh with {"refresh_token": ...}: returns a new access token."""
        payload = verify_refresh(req.json().get("refresh_token", ""))
        if payload is None:
            raise HttpError(401, "invalid refresh token")
        return json_response({"access_token": issue_access(payload["sub"], payload["org"], payload["role"])})
    ''')
    refresh.lines.append("")

    reset = Doc("tallyhub/auth/reset.py")
    reset.add('''
    """Password reset by emailed link."""
    import hashlib
    import random
    import string

    from tallyhub.core.clock import now_iso
    from tallyhub.core.db import execute, query_one
    from tallyhub.core.http import json_response
    from tallyhub.integrations.mailpost import send_template

    ALPHABET = string.ascii_letters + string.digits
    ''').gap()
    reset.add('''
    def start_reset(req):
        """POST /auth/reset {"email": ...}. Always answers 202 so the endpoint does not reveal accounts."""
        email = req.json().get("email", "").strip().lower()
        user = query_one("SELECT id FROM users WHERE email = ?", (email,))
        if user:
            token = "".join(random.choices(ALPHABET, k=32))
            digest = hashlib.sha256(token.encode()).hexdigest()
            execute("INSERT INTO password_resets (user_id, token_hash, created_at) VALUES (?, ?, ?)",
                    (user["id"], digest, now_iso()))
            send_template(email, "password_reset", {"link": f"https://app.tallyhub.example/reset?token={token}"})
        return json_response({"status": "sent"}, status=202)
    ''', tag="P-RESET-RANDOM", mark=(6, 6)).gap()
    reset.add('''
    def finish_reset(req):
        """POST /auth/reset/finish {"token": ..., "password": ...}. Tokens are single use and last one hour."""
        from tallyhub.auth.passwords import hash_password

        data = req.json()
        digest = hashlib.sha256(data.get("token", "").encode()).hexdigest()
        row = query_one(
            "SELECT user_id FROM password_resets WHERE token_hash = ? AND used_at IS NULL "
            "AND created_at > datetime('now', '-1 hour')", (digest,))
        if row is None:
            return json_response({"error": "invalid or expired token"}, status=400)
        execute("UPDATE users SET password_hash = ? WHERE id = ?", (hash_password(data.get("password", "")), row["user_id"]))
        execute("UPDATE password_resets SET used_at = ? WHERE token_hash = ?", (now_iso(), digest))
        return json_response({"status": "changed"})
    ''')
    reset.lines.append("")

    Doc("tallyhub/auth/passwords.py").add('''
    """Password hashing with scrypt."""
    import hashlib
    import hmac
    import os


    def hash_password(password):
        if len(password) < 12:
            raise ValueError("password must be at least 12 characters")
        salt = os.urandom(16)
        digest = hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)
        return salt.hex() + "$" + digest.hex()


    def check_password(password, stored):
        salt_hex, digest_hex = stored.split("$", 1)
        digest = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt_hex), n=2**14, r=8, p=1)
        return hmac.compare_digest(digest.hex(), digest_hex)
    ''').lines.append("")

    Doc("tallyhub/auth/mfa.py").add('''
    """TOTP second factor (RFC 6238)."""
    import base64
    import hashlib
    import hmac
    import struct
    import time


    def totp(secret_b32, at=None, step=30, digits=6):
        counter = int((at or time.time()) // step)
        key = base64.b32decode(secret_b32, casefold=True)
        mac = hmac.new(key, struct.pack(">Q", counter), hashlib.sha1).digest()
        offset = mac[-1] & 0x0F
        code = (struct.unpack(">I", mac[offset:offset + 4])[0] & 0x7FFFFFFF) % 10**digits
        return str(code).zfill(digits)


    def check_code(secret_b32, code):
        now = time.time()
        return any(hmac.compare_digest(totp(secret_b32, now + drift), code) for drift in (-30, 0, 30))
    ''').lines.append("")

    Doc("tallyhub/auth/login.py").add('''
    """POST /auth/login: email, password, and a TOTP code when MFA is on."""
    from tallyhub.auth.mfa import check_code
    from tallyhub.auth.passwords import check_password
    from tallyhub.auth.sessions import cookie_header, create_session
    from tallyhub.core.db import query_one
    from tallyhub.core.http import json_response
    from tallyhub.core.ratelimit import hit


    def login(req):
        data = req.json()
        email = str(data.get("email", "")).strip().lower()
        if not hit(f"login:{req.remote_addr}", limit=10, window=60) or not hit(f"login:{email}", limit=5, window=300):
            return json_response({"error": "too many attempts"}, status=429)
        user = query_one("SELECT id, password_hash, mfa_secret FROM users WHERE email = ?", (email,))
        if user is None or not check_password(str(data.get("password", "")), user["password_hash"]):
            return json_response({"error": "wrong email or password"}, status=401)
        if user["mfa_secret"] and not check_code(user["mfa_secret"], str(data.get("code", ""))):
            return json_response({"error": "wrong code"}, status=401)
        resp = json_response({"status": "ok"})
        resp.headers["Set-Cookie"] = cookie_header(create_session(user["id"]))
        return resp
    ''').lines.append("")

    Doc("tallyhub/core/ratelimit.py").add('''
    """Fixed-window rate limits kept in SQLite."""
    import time

    from tallyhub.core.db import execute, query_one


    def hit(key, limit, window):
        """Count one request for key; False once the window's limit is passed."""
        bucket = int(time.time() // window)
        execute("INSERT INTO rate_limits (key, bucket, hits) VALUES (?, ?, 1) "
                "ON CONFLICT (key, bucket) DO UPDATE SET hits = hits + 1", (key, bucket))
        row = query_one("SELECT hits FROM rate_limits WHERE key = ? AND bucket = ?", (key, bucket))
        return row["hits"] <= limit
    ''').lines.append("")


def gen_integrations():
    Doc("tallyhub/integrations/__init__.py").add('"""Inbound webhooks from payment, shipping, mail, and ledger providers, and outbound helpers."""').lines.append("")
    Doc("tallyhub/integrations/paylane.py").add('''
    """Paylane card payments. Paylane signs each webhook with HMAC-SHA256 in X-Paylane-Signature."""
    import json

    from tallyhub.core.crypto import verify
    from tallyhub.core.http import HttpError, json_response
    from tallyhub.core.secrets import load_secret
    from tallyhub.modules.payments import service as payments


    def handle(req):
        if not verify(load_secret("PAYLANE_WEBHOOK_SECRET"), req.body, req.headers.get("X-Paylane-Signature", "")):
            raise HttpError(401, "bad signature")
        event = json.loads(req.body)
        if event.get("type") == "payment.succeeded":
            payments.record_provider_payment(event["org_id"], event["invoice_id"], event["amount"], event["id"])
        elif event.get("type") == "payment.refunded":
            payments.record_provider_refund(event["org_id"], event["payment_id"], event["amount"], event["id"])
        return json_response({"ok": True})
    ''').lines.append("")

    Doc("tallyhub/integrations/shipfast.py").add('''
    """Shipfast delivery updates. Shipfast signs each webhook with HMAC-SHA256 in X-Shipfast-Signature."""
    import json

    from tallyhub.core.crypto import verify
    from tallyhub.core.http import HttpError, json_response
    from tallyhub.core.secrets import load_secret
    from tallyhub.modules.shipments import repo as shipments


    def handle(req):
        signature = req.headers.get("X-Shipfast-Signature", "")
        if not verify(load_secret("SHIPFAST_WEBHOOK_SECRET"), req.body, signature):
            raise HttpError(401, "bad signature")
        event = json.loads(req.body)
        shipment = shipments.find_by_tracking(event.get("tracking_code", ""))
        if shipment:
            shipments.update(shipment["org_id"], shipment["id"], {"status": event.get("status", "in_transit")})
        return json_response({"ok": True})
    ''').lines.append("")

    mailpost = Doc("tallyhub/integrations/mailpost.py")
    mailpost.add('''
    """Mailpost transactional email: sending, and bounce webhooks."""
    import hashlib
    import hmac
    import json
    import urllib.request

    from tallyhub.core.http import HttpError, json_response
    from tallyhub.core.secrets import load_secret

    API = "https://api.mailpost.example/v2"


    def send_template(to, template, variables):
        body = json.dumps({"to": to, "template": template, "variables": variables}).encode()
        request = urllib.request.Request(f"{API}/send", data=body, method="POST",
                                         headers={"Authorization": f"Bearer {load_secret('MAILPOST_API_KEY')}",
                                                  "Content-Type": "application/json"})
        with urllib.request.urlopen(request, timeout=10) as response:
            return response.status


    def send_document(org_id, customer_id, kind, document_id):
        from tallyhub.modules.contacts.repo import billing_contact

        contact = billing_contact(org_id, customer_id)
        if contact:
            send_template(contact["email"], f"{kind}_ready", {"document_id": document_id})
    ''').gap()
    mailpost.add('''
    def handle_bounce(req):
        """Mailpost posts bounces and complaints here, signed in X-Mailpost-Signature."""
        expected = hmac.new(load_secret("MAILPOST_WEBHOOK_SECRET").encode(), req.body, hashlib.sha256).hexdigest()
        if req.headers.get("X-Mailpost-Signature", "") != expected:
            raise HttpError(401, "bad signature")
        event = json.loads(req.body)
        from tallyhub.modules.contacts.repo import mark_bounced

        mark_bounced(event.get("email", ""), event.get("kind", "bounce"))
        return json_response({"ok": True})
    ''', tag="P-TIMING-CMP", mark=(3, 4))
    mailpost.lines.append("")

    ledgerly = Doc("tallyhub/integrations/ledgerly.py")
    ledgerly.add('''
    """Ledgerly bank settlements. Ledgerly posts a settlement when a customer's bank transfer clears,
    and we mark the matching invoice paid."""
    import json

    from tallyhub.core.http import HttpError, json_response
    from tallyhub.modules.invoices import service as invoices
    ''').gap()
    ledgerly.add('''
    def handle_settlement(req):
        """POST /webhooks/ledgerly. Body: {"org_id", "invoice_id", "amount_cents", "reference"}."""
        # TODO: check X-Ledgerly-Signature like paylane.handle does, once Ledgerly rotates our key.
        try:
            event = json.loads(req.body)
        except ValueError as exc:
            raise HttpError(400, "bad body") from exc
        invoice = invoices.settle(event["org_id"], event["invoice_id"], int(event["amount_cents"]), event["reference"])
        if invoice is None:
            raise HttpError(404, "no such invoice")
        return json_response({"status": invoice["status"]})
    ''', tag="P-WEBHOOK-NOSIG", mark=(3, 8))
    ledgerly.lines.append("")

    avatars = Doc("tallyhub/integrations/avatars.py")
    avatars.add('''
    """Avatar images from a URL the member gives (Gravatar, a company CDN, and so on)."""
    import urllib.request

    MAX_BYTES = 2 * 1024 * 1024
    ''').gap()
    avatars.add('''
    def fetch_avatar(url):
        """Download the image at url. Raises ValueError for anything that is not an image."""
        request = urllib.request.Request(url, headers={"User-Agent": "tallyhub-avatar/1.0"})
        with urllib.request.urlopen(request, timeout=5) as response:
            content_type = response.headers.get("Content-Type", "")
            data = response.read(MAX_BYTES)
        if not content_type.startswith("image/"):
            raise ValueError(f"not an image: {content_type}")
        return data
    ''', tag="P-SSRF-AVATAR", mark=(3, 4))
    avatars.lines.append("")

    Doc("tallyhub/integrations/registry.py").add('''
    """Inbound webhook routes, one per provider."""
    from tallyhub.integrations import ledgerly, mailpost, paylane, shipfast

    WEBHOOKS = {
        "/webhooks/paylane": paylane.handle,
        "/webhooks/shipfast": shipfast.handle,
        "/webhooks/mailpost": mailpost.handle_bounce,
        "/webhooks/ledgerly": ledgerly.handle_settlement,
    }
    ''').lines.append("")


def gen_jobs():
    Doc("tallyhub/jobs/__init__.py").add('"""Background jobs, run by the worker deployment."""').lines.append("")
    Doc("tallyhub/jobs/queue.py").add('''
    """A small job queue in SQLite. Jobs are JSON objects; binary fields are base64 text."""
    import json

    from tallyhub.core.clock import now_iso
    from tallyhub.core.db import execute, query_one


    def enqueue(kind, payload):
        return execute("INSERT INTO jobs (kind, payload, created_at) VALUES (?, ?, ?)",
                       (kind, json.dumps(payload), now_iso()))


    def claim(kind):
        row = query_one("SELECT id, payload FROM jobs WHERE kind = ? AND claimed_at IS NULL ORDER BY id LIMIT 1", (kind,))
        if row is None:
            return None
        execute("UPDATE jobs SET claimed_at = ? WHERE id = ?", (now_iso(), row["id"]))
        return {"id": row["id"], **json.loads(row["payload"])}


    def finish(job_id, error=None):
        execute("UPDATE jobs SET finished_at = ?, error = ? WHERE id = ?", (now_iso(), error, job_id))
    ''').lines.append("")

    worker = Doc("tallyhub/jobs/import_worker.py")
    worker.add('''
    """Imports customers and invoices from CSV files uploaded in the import wizard."""
    import base64
    import csv
    import io
    import pickle

    from tallyhub.core.storage import get_object
    from tallyhub.jobs.queue import claim, finish
    from tallyhub.modules.customers import service as customers
    ''').gap()
    worker.add('''
    def run_once():
        job = claim("import")
        if job is None:
            return False
        try:
            mapping = pickle.loads(base64.b64decode(job["mapping"])) if job.get("mapping") else {}
            rows = csv.DictReader(io.StringIO(get_object(job["file_key"]).decode("utf-8-sig")))
            for row in rows:
                record = {target: row.get(source, "") for source, target in mapping.items()} if mapping else row
                customers.create(job["org_id"], job["user_id"], record)
            finish(job["id"])
        except Exception as exc:  # noqa: BLE001 - one bad file must not stop the worker
            finish(job["id"], error=str(exc)[:500])
        return True
    ''', tag="P-PICKLE-IMPORT", mark=(6, 6))
    worker.lines.append("")

    export = Doc("tallyhub/jobs/export_worker.py")
    export.add('''
    """Renders the polished PDF layout with wkhtmltopdf and stores it."""
    import subprocess
    import tempfile
    from pathlib import Path

    from tallyhub.core.storage import put_object
    from tallyhub.jobs.queue import claim, finish
    from tallyhub.templates import render_html
    ''').gap()
    export.add('''
    def render_pdf_file(html):
        """HTML in, PDF bytes out. Arguments are a list; no shell is involved."""
        with tempfile.TemporaryDirectory() as tmp:
            src, out = Path(tmp, "doc.html"), Path(tmp, "doc.pdf")
            src.write_text(html, encoding="utf-8")
            subprocess.run(["wkhtmltopdf", "--quiet", "--disable-local-file-access", str(src), str(out)],
                           check=True, timeout=60)
            return out.read_bytes()
    ''', tag="D-SUBPROCESS-LIST", mark=(6, 7)).gap()
    export.add('''
    def run_once():
        job = claim("export_pdf")
        if job is None:
            return False
        try:
            data = render_pdf_file(render_html(job["kind"], job["document"]))
            put_object(f"pdf/{job['org_id']}/{job['kind']}-{job['document']['id']}.pdf", data, "application/pdf")
            finish(job["id"])
        except Exception as exc:  # noqa: BLE001
            finish(job["id"], error=str(exc)[:500])
        return True
    ''')
    export.lines.append("")

    Doc("tallyhub/jobs/reminders.py").add('''
    """Sends payment reminders for invoices due in the next three days."""
    from datetime import timedelta

    from tallyhub.core.clock import now
    from tallyhub.integrations.mailpost import send_document
    from tallyhub.modules.invoices import repo as invoices


    def run_once():
        today = now().date()
        for invoice in invoices.due_between(today.isoformat(), (today + timedelta(days=3)).isoformat()):
            send_document(invoice["org_id"], invoice["customer_id"], "invoice_reminder", invoice["id"])
    ''').lines.append("")

    Doc("tallyhub/jobs/cleanup.py").add('''
    """Nightly cleanup: expired sessions, used reset tokens, finished jobs older than 30 days."""
    from tallyhub.core.db import execute


    def run_once():
        execute("DELETE FROM sessions WHERE created_at < datetime('now', '-1 day')")
        execute("DELETE FROM password_resets WHERE used_at IS NOT NULL OR created_at < datetime('now', '-1 day')")
        execute("DELETE FROM jobs WHERE finished_at < datetime('now', '-30 days')")
        execute("DELETE FROM rate_limits WHERE bucket < strftime('%s', 'now') / 3600 - 48")
    ''').lines.append("")

    Doc("tallyhub/jobs/main.py").add('''
    """Worker entry point: runs every job kind in a loop."""
    import time

    from tallyhub.jobs import cleanup, export_worker, import_worker, reminders

    LOOP = (import_worker.run_once, export_worker.run_once)


    def main():
        last_daily = 0.0
        while True:
            busy = any(job() for job in LOOP)
            if time.time() - last_daily > 24 * 3600:
                reminders.run_once()
                cleanup.run_once()
                last_daily = time.time()
            if not busy:
                time.sleep(2)


    if __name__ == "__main__":
        main()
    ''').lines.append("")

    Doc("tallyhub/templates.py").add('''
    """HTML templates for the PDF export. Every value is escaped."""
    from html import escape


    def render_html(kind, document):
        rows = "".join(f"<tr><th>{escape(str(k))}</th><td>{escape(str(v))}</td></tr>" for k, v in document.items())
        return f"<html><body><h1>{escape(kind.title())}</h1><table>{rows}</table></body></html>"
    ''').lines.append("")


def gen_imports():
    Doc("tallyhub/imports/__init__.py").add('"""The import wizard: upload a CSV or a bundle, map columns, queue the import."""').lines.append("")
    handlers = Doc("tallyhub/imports/handlers.py")
    handlers.add('''
    """HTTP handlers for the import wizard."""
    import base64

    from tallyhub.core.auth import require_org, require_role
    from tallyhub.core.http import HttpError, json_response
    from tallyhub.core.storage import put_object
    from tallyhub.imports.archive import unpack_bundle
    from tallyhub.jobs.queue import enqueue
    ''').gap()
    handlers.add('''
    def start_import(req):
        """POST /api/imports {"file": base64 CSV, "mapping": saved mapping from the wizard, base64}."""
        org_id = require_org(req)
        require_role(req, "owner", "admin")
        data = req.json()
        try:
            content = base64.b64decode(data["file"])
        except (KeyError, ValueError) as exc:
            raise HttpError(400, "file must be base64") from exc
        key = put_object(f"imports/{org_id}/{len(content)}-{abs(hash(content))}.csv", content, "text/csv")
        job_id = enqueue("import", {"org_id": org_id, "user_id": req.user["id"], "file_key": key,
                                    "mapping": data.get("mapping")})
        return json_response({"job_id": job_id}, status=202)
    ''', tag="P-PICKLE-IMPORT", mark=(11, 12)).gap()
    handlers.add('''
    def upload_bundle(req):
        """POST /api/imports/bundle: a .tar.gz export from another tallyhub account."""
        org_id = require_org(req)
        require_role(req, "owner", "admin")
        files = unpack_bundle(org_id, req.body)
        return json_response({"files": files}, status=201)
    ''')
    handlers.lines.append("")

    archive = Doc("tallyhub/imports/archive.py")
    archive.add('''
    """Bundles: .tar.gz exports with CSV files and attachments."""
    import io
    import os
    import tarfile
    import tempfile

    from tallyhub.core.storage import ROOT
    ''').gap()
    archive.add('''
    def unpack_bundle(org_id, data):
        """Extract an uploaded bundle into the organisation's import folder and list the files."""
        dest = ROOT / "imports" / str(org_id) / "bundle"
        dest.mkdir(parents=True, exist_ok=True)
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
            tar.extractall(dest)
            return [member.name for member in tar.getmembers() if member.isfile()]
    ''', tag="P-TAR-SLIP", mark=(5, 6)).gap()
    archive.add('''
    def unpack_fonts(data):
        """Extract the PDF font pack that ships with each release (built in CI, uploaded by staff only)."""
        dest = tempfile.mkdtemp(prefix="fonts-")
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
            tar.extractall(dest, filter="data")
        return sorted(os.listdir(dest))
    ''', tag="D-TAR-FILTER", mark=(4, 5))
    archive.lines.append("")


def gen_admin():
    Doc("tallyhub/admin/__init__.py").add('"""Staff-only tools. Roles are enforced by the route table in tallyhub/routes.py."""').lines.append("")
    admin = Doc("tallyhub/admin/handlers.py")
    admin.add('''
    """Staff tools: list organisations, suspend one, read usage, sign in as a user for support."""
    from tallyhub.auth.sessions import cookie_header, create_session
    from tallyhub.core.audit import record
    from tallyhub.core.db import execute, query, query_one
    from tallyhub.core.http import HttpError, json_response


    def list_orgs(req):
        return json_response(query("SELECT id, name, plan, status, created_at FROM orgs ORDER BY id DESC LIMIT 500"))


    def suspend_org(req, org_id):
        execute("UPDATE orgs SET status = 'suspended' WHERE id = ?", (org_id,))
        record(org_id, req.user["id"], "org.suspended", org_id)
        return json_response({"status": "suspended"})


    def usage(req, org_id):
        return json_response(query_one("SELECT * FROM org_usage WHERE org_id = ?", (org_id,)) or {})
    ''').gap()
    admin.add('''
    def impersonate(req):
        """Sign in as another user to reproduce a support ticket. The session records who started it."""
        target = query_one("SELECT id, org_id FROM users WHERE id = ?", (req.json().get("user_id"),))
        if target is None:
            raise HttpError(404, "no such user")
        session_id = create_session(target["id"], impersonated_by=req.user["id"])
        record(target["org_id"], req.user["id"], "user.impersonated", target["id"])
        resp = json_response({"status": "ok"})
        resp.headers["Set-Cookie"] = cookie_header(session_id)
        return resp
    ''', tag="P-ADMIN-IMPERSONATE", mark=(3, 9))
    admin.lines.append("")


def payments_service(doc, values):
    doc.add('''
    def record_provider_payment(org_id, invoice_id, amount_cents, provider_ref):
        """A card payment confirmed by Paylane: store it and settle the invoice."""
        from tallyhub.modules.invoices import service as invoices

        row = repo.insert(org_id, {"invoice_id": invoice_id, "amount_cents": int(amount_cents), "method": "card",
                                   "reference": provider_ref, "status": "succeeded", "created_at": now_iso()})
        invoices.settle(org_id, invoice_id, int(amount_cents), provider_ref)
        return row


    def record_provider_refund(org_id, payment_id, amount_cents, provider_ref):
        """A refund confirmed by Paylane."""
        from tallyhub.modules.refunds import repo as refunds

        return refunds.insert(org_id, {"payment_id": payment_id, "amount_cents": int(amount_cents),
                                       "reason": provider_ref, "status": "succeeded", "created_at": now_iso()})
    ''')


def shipments_repo(doc, values):
    doc.gap().add('''
    def find_by_tracking(tracking_code):
        """The shipment with this carrier tracking code, in any organisation (codes are unique per carrier)."""
        return query_one(f"SELECT {', '.join(COLUMNS)}, org_id FROM {TABLE} WHERE tracking_code = ?", (tracking_code,))
    ''')


def contacts_repo(doc, values):
    doc.gap().add('''
    def billing_contact(org_id, customer_id):
        """The customer's billing contact, if one is set."""
        return query_one(f"SELECT {', '.join(COLUMNS)} FROM {TABLE} WHERE org_id = ? AND customer_id = ? AND role = 'billing'",
                         (org_id, customer_id))


    def mark_bounced(email, kind):
        """Stop mailing an address after a hard bounce or a complaint."""
        execute(f"UPDATE {TABLE} SET email_status = ? WHERE email = ?", (kind, email))
    ''')


EXTRAS.update({
    ("payments", "service"): [payments_service],
    ("shipments", "repo"): [shipments_repo],
    ("contacts", "repo"): [contacts_repo],
})


def gen_modules():
    for name, sing, fields in MODULES:
        Doc(f"tallyhub/modules/{name}/__init__.py").add(f'"""{words(name).capitalize()}."""').lines.append("")
        gen_handlers(name, sing, fields, EXTRAS.get((name, "handlers"), []))
        gen_repo(name, sing, fields, EXTRAS.get((name, "repo"), []))
        gen_service(name, sing, fields, EXTRAS.get((name, "service"), []))
        gen_schemas(name, sing, fields)
        gen_test(name, sing, fields)


def gen_routes():
    doc = Doc("tallyhub/routes.py")
    doc.add('''
    """The route table. The router signs the caller in for every route that is not public, then checks
    roles when a route lists them. Handlers check the organisation themselves."""
    from dataclasses import dataclass

    from tallyhub.admin import handlers as admin
    from tallyhub.auth import login, refresh, reset
    from tallyhub.imports import handlers as imports
    from tallyhub.integrations.registry import WEBHOOKS
    ''')
    for name, _, _ in MODULES:
        doc.lines.append(f"from tallyhub.modules.{name} import handlers as {name}")
    doc.gap()
    doc.add('''
    @dataclass(frozen=True)
    class Route:
        method: str
        path: str
        handler: object
        roles: tuple = ()
        public: bool = False


    ROUTES = [
        Route("POST", "/auth/login", login.login, public=True),
        Route("POST", "/auth/refresh", refresh.refresh_access, public=True),
        Route("POST", "/auth/reset", reset.start_reset, public=True),
        Route("POST", "/auth/reset/finish", reset.finish_reset, public=True),
        Route("POST", "/api/imports", imports.start_import),
        Route("POST", "/api/imports/bundle", imports.upload_bundle),
    ]
    ''')
    for name, sing, _ in MODULES:
        base = "/api/" + name.replace("_", "-")
        doc.lines += [
            f'ROUTES += [',
            f'    Route("GET", "{base}", {name}.list_{name}),',
            f'    Route("GET", "{base}/search", {name}.search_{name}),',
            f'    Route("POST", "{base}/archive", {name}.archive_{name}),',
            f'    Route("GET", "{base}/{{id}}", {name}.get_{sing}),',
            f'    Route("POST", "{base}", {name}.create_{sing}),',
            f'    Route("PATCH", "{base}/{{id}}", {name}.update_{sing}),',
            f'    Route("DELETE", "{base}/{{id}}", {name}.delete_{sing}),',
            f'    Route("GET", "{base}/{{id}}/history", {name}.get_{sing}_history),',
        ]
        if name in STATUS_MODULES:
            doc.lines.append(f'    Route("POST", "{base}/{{id}}/status", {name}.set_{sing}_status),')
        if name in PDF_MODULES:
            doc.lines.append(f'    Route("GET", "{base}/{{id}}/pdf", {name}.download_{sing}_pdf),')
        if name in EXPORT_MODULES:
            doc.lines.append(f'    Route("GET", "{base}/export.csv", {name}.export_{name}_csv),')
        if name == "invoices":
            doc.lines.append(f'    Route("POST", "{base}/{{id}}/send", invoices.send_invoice),')
        if name == "members":
            doc.lines.append(f'    Route("PUT", "{base}/{{id}}/avatar", members.set_avatar),')
        doc.lines.append("]")
    doc.gap()
    doc.add('''
    ROUTES += [
        Route("GET", "/admin/orgs", admin.list_orgs, roles=("staff",)),
        Route("POST", "/admin/orgs/{id}/suspend", admin.suspend_org, roles=("staff",)),
        Route("GET", "/admin/orgs/{id}/usage", admin.usage, roles=("staff",)),
        Route("POST", "/admin/impersonate", admin.impersonate),
    ]
    ''', tag="P-ADMIN-IMPERSONATE", mark=(5, 5))
    doc.add('''
    ROUTES += [Route("POST", path, handler, public=True) for path, handler in WEBHOOKS.items()]
    ''')
    doc.lines.append("")

    Doc("tallyhub/app.py").add('''
    """WSGI-style application: match a route, run middleware, call the handler."""
    import re

    from tallyhub.core.auth import require_role, require_user
    from tallyhub.core.http import HttpError, Request, Response, json_response
    from tallyhub.core.middleware import api_cors, public_cors, request_id, security_headers, session_middleware
    from tallyhub.routes import ROUTES

    _COMPILED = [(route, re.compile("^" + re.sub(r"\\{(\\w+)\\}", r"(?P<\\1>[^/]+)", route.path) + "$")) for route in ROUTES]


    def match(method, path):
        for route, pattern in _COMPILED:
            found = pattern.match(path)
            if found and route.method == method:
                return route, found.groupdict()
        return None, {}


    def handle(req: Request) -> Response:
        req = session_middleware(req)
        route, params = match(req.method, req.path)
        try:
            if route is None:
                raise HttpError(404, "not found")
            if not route.public:
                require_user(req)
                if route.roles:
                    require_role(req, *route.roles)
            resp = route.handler(req, *params.values())
        except HttpError as exc:
            resp = json_response({"error": exc.message}, status=exc.status)
        except ValueError as exc:
            resp = json_response({"error": str(exc)}, status=422)
        for step in (public_cors, api_cors, request_id, security_headers):
            resp = step(req, resp)
        return resp
    ''').lines.append("")


# --- CI, container, infrastructure, Kubernetes, docs -----------------------------------------------------

CHECKOUT = "actions/checkout@692973e3d937129bcbf40652eb9f2f61becf3332  # v4.1.7"
SETUP_PY = "actions/setup-python@39cd14951b08e74b54015e9e001cdefcf80e669f  # v5.1.1"
UPLOAD = "actions/upload-artifact@50769540e7f4bd5e21e526ee35c689e35e0d6874  # v4.4.0"
DOWNLOAD = "actions/download-artifact@fa0a91b85d4f404e444e00e005971372dc801d16  # v4.1.8"
LABELER = "actions/labeler@8558fd74291d67161a8a78ce36a881fa63b766a9  # v5.0.0"


def gen_ci():
    Doc(".github/workflows/ci.yml").add(sub('''
    name: CI
    on:
      push:
        branches: [main]
      pull_request:
    permissions:
      contents: read
    jobs:
      test:
        runs-on: ubuntu-latest
        steps:
          - uses: @CHECKOUT@
          - uses: @SETUP_PY@
            with:
              python-version: "3.12"
          - run: python -m pip install -r requirements.txt
          - run: ./scripts/check.sh
    ''', checkout=CHECKOUT, setup_py=SETUP_PY)).lines.append("")

    Doc(".github/workflows/lint.yml").add(sub('''
    name: Lint
    on:
      pull_request:
    permissions:
      contents: read
    jobs:
      ruff:
        runs-on: ubuntu-latest
        steps:
          - uses: @CHECKOUT@
          - uses: @SETUP_PY@
            with:
              python-version: "3.12"
          - run: python -m pip install ruff==0.6.9
          - run: ruff check tallyhub tests
    ''', checkout=CHECKOUT, setup_py=SETUP_PY)).lines.append("")

    build = Doc(".github/workflows/preview-build.yml")
    build.add(sub('''
    name: Preview build
    on:
      pull_request:
        branches: [main]
    permissions:
      contents: read
    jobs:
      build:
        runs-on: ubuntu-latest
        steps:
          - uses: @CHECKOUT@
          - uses: @SETUP_PY@
            with:
              python-version: "3.12"
          - run: python -m pip install -r requirements.txt
          - name: Build preview bundle
            run: ./scripts/build-preview.sh dist
          - uses: @UPLOAD@
            with:
              name: preview-dist
              path: dist/
    ''', checkout=CHECKOUT, setup_py=SETUP_PY, upload=UPLOAD), tag="P-CI-ARTIFACT", mark=(16, 21))
    build.lines.append("")

    deploy = Doc(".github/workflows/preview-deploy.yml")
    deploy.add(sub('''
    name: Preview deploy
    on:
      workflow_run:
        workflows: ["Preview build"]
        types: [completed]
    permissions:
      contents: read
      actions: read
      pull-requests: write
    jobs:
      deploy:
        if: github.event.workflow_run.conclusion == 'success'
        runs-on: ubuntu-latest
        environment: preview
        steps:
          - uses: @DOWNLOAD@
            with:
              name: preview-dist
              path: dist
              run-id: ${{ github.event.workflow_run.id }}
              github-token: ${{ secrets.GITHUB_TOKEN }}
          - name: Deploy preview
            env:
              PREVIEW_DEPLOY_TOKEN: ${{ secrets.PREVIEW_DEPLOY_TOKEN }}
              PR_NUMBER: ${{ github.event.workflow_run.pull_requests[0].number }}
            run: bash dist/deploy.sh "$PR_NUMBER"
    ''', download=DOWNLOAD), tag="P-CI-ARTIFACT", mark=(16, 26))
    deploy.lines.append("")

    Doc(".github/workflows/labeler.yml").add(sub('''
    name: Labeler
    on:
      pull_request_target:
        types: [opened, synchronize]
    permissions:
      contents: read
      pull-requests: write
    jobs:
      label:
        runs-on: ubuntu-latest
        steps:
          - uses: @LABELER@
            with:
              repo-token: ${{ secrets.GITHUB_TOKEN }}
              configuration-path: .github/labeler-config.yml
    ''', labeler=LABELER), tag="D-CI-LABELER", mark=(1, 15)).lines.append("")

    Doc(".github/labeler-config.yml").add('''
    api:
      - changed-files:
          - any-glob-to-any-file: "tallyhub/**"
    infra:
      - changed-files:
          - any-glob-to-any-file: ["infra/**", "deploy/**"]
    ci:
      - changed-files:
          - any-glob-to-any-file: ".github/**"
    ''').lines.append("")

    Doc(".github/workflows/release.yml").add(sub('''
    name: Release
    on:
      push:
        tags: ["v*"]
    permissions:
      contents: read
      id-token: write
      packages: write
    jobs:
      image:
        runs-on: ubuntu-latest
        environment: production
        steps:
          - uses: @CHECKOUT@
          - name: Log in to the registry
            run: echo "$REGISTRY_PASSWORD" | docker login ghcr.io -u "$GITHUB_ACTOR" --password-stdin
            env:
              REGISTRY_PASSWORD: ${{ secrets.GITHUB_TOKEN }}
          - name: Build and push
            run: |
              docker build -t "ghcr.io/${GITHUB_REPOSITORY}:${GITHUB_REF_NAME}" .
              docker push "ghcr.io/${GITHUB_REPOSITORY}:${GITHUB_REF_NAME}"
    ''', checkout=CHECKOUT)).lines.append("")

    Doc(".github/workflows/stale.yml").add('''
    name: Stale
    on:
      schedule:
        - cron: "30 1 * * *"
    permissions:
      issues: write
      pull-requests: write
    jobs:
      stale:
        runs-on: ubuntu-latest
        steps:
          - uses: actions/stale@28ca1036281a5e5922ead5184a1bbf96e5fc984e  # v9.0.0
            with:
              days-before-stale: 60
              days-before-close: 14
    ''').lines.append("")

    Doc(".github/dependabot.yml").add('''
    version: 2
    updates:
      - package-ecosystem: pip
        directory: /
        schedule:
          interval: weekly
      - package-ecosystem: github-actions
        directory: /
        schedule:
          interval: weekly
      - package-ecosystem: npm
        directory: /frontend
        schedule:
          interval: weekly
    ''').lines.append("")


def gen_scripts():
    Doc("scripts/check.sh").add('''
    #!/usr/bin/env bash
    # Compile every module and run the unit tests.
    set -euo pipefail
    cd "$(dirname "$0")/.."
    python3 -m compileall -q tallyhub
    python3 -m unittest discover -s tests -t . -q
    ''').lines.append("")
    Doc("scripts/build-preview.sh").add('''
    #!/usr/bin/env bash
    # Builds the preview bundle: the app, the frontend, and the deploy script that the preview workflow runs.
    set -euo pipefail
    out="${1:-dist}"
    rm -rf "$out" && mkdir -p "$out"
    cp -R tallyhub requirements.txt "$out/"
    (cd frontend && npm ci --ignore-scripts && npm run build) && cp -R frontend/build "$out/static"
    cp scripts/deploy-preview.sh "$out/deploy.sh"
    ''').lines.append("")
    Doc("scripts/deploy-preview.sh").add('''
    #!/usr/bin/env bash
    # Deploys dist/ to the preview cluster as pr-<number>. Needs PREVIEW_DEPLOY_TOKEN.
    set -euo pipefail
    pr="${1:?pr number}"
    curl -fsS -X POST "https://previews.tallyhub.example/api/deploy" \\
      -H "Authorization: Bearer ${PREVIEW_DEPLOY_TOKEN}" \\
      -F "name=pr-${pr}" -F "bundle=@<(tar -czf - -C "$(dirname "$0")" .)"
    ''').lines.append("")
    Doc("scripts/seed_dev.py").add('''
    """Creates a local database with two organisations and a few rows for development."""
    import sqlite3

    SCHEMA = """
    CREATE TABLE IF NOT EXISTS orgs (id INTEGER PRIMARY KEY, name TEXT, plan TEXT, status TEXT, created_at TEXT);
    CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, org_id INTEGER, email TEXT UNIQUE, role TEXT,
                                      password_hash TEXT, mfa_secret TEXT);
    CREATE TABLE IF NOT EXISTS sessions (id TEXT PRIMARY KEY, user_id INTEGER, impersonated_by INTEGER, created_at TEXT);
    """


    def main(path="tallyhub.sqlite3"):
        conn = sqlite3.connect(path)
        conn.executescript(SCHEMA)
        conn.executemany("INSERT OR IGNORE INTO orgs (id, name, plan, status) VALUES (?, ?, ?, 'active')",
                         [(1, "Acme Ltd", "growth"), (2, "Globex", "starter")])
        conn.commit()


    if __name__ == "__main__":
        main()
    ''').lines.append("")


def gen_container():
    Doc("Dockerfile").add('''
    FROM python:3.12-slim AS build
    WORKDIR /app
    COPY requirements.txt .
    RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

    FROM python:3.12-slim
    RUN useradd --create-home --uid 10001 app
    WORKDIR /app
    COPY --from=build /install /usr/local
    COPY tallyhub ./tallyhub
    USER 10001
    EXPOSE 8000
    CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "4", "tallyhub.wsgi:application"]
    ''').lines.append("")
    Doc("requirements.txt").add('''
    gunicorn==23.0.0
    ''').lines.append("")
    Doc("docker-compose.yml").add('''
    services:
      api:
        build: .
        ports: ["127.0.0.1:8000:8000"]
        env_file: .env
        volumes: ["./storage:/app/storage"]
      worker:
        build: .
        command: ["python", "-m", "tallyhub.jobs.main"]
        env_file: .env
    ''').lines.append("")
    Doc(".env.example").add('''
    TALLYHUB_ENV=development
    TALLYHUB_DB=tallyhub.sqlite3
    TOKEN_SECRET=change-me
    PAYLANE_WEBHOOK_SECRET=change-me
    SHIPFAST_WEBHOOK_SECRET=change-me
    MAILPOST_WEBHOOK_SECRET=change-me
    MAILPOST_API_KEY=change-me
    ''').lines.append("")
    Doc(".gitignore").add('''
    __pycache__/
    *.sqlite3
    .env
    storage/
    dist/
    frontend/node_modules/
    frontend/build/
    ''').lines.append("")
    Doc("tallyhub/wsgi.py").add('''
    """WSGI adapter for gunicorn."""
    from http.cookies import SimpleCookie
    from urllib.parse import parse_qsl

    from tallyhub.app import handle
    from tallyhub.core.http import Request

    MAX_BODY = 10 * 1024 * 1024


    def application(environ, start_response):
        length = min(int(environ.get("CONTENT_LENGTH") or 0), MAX_BODY)
        cookies = {k: v.value for k, v in SimpleCookie(environ.get("HTTP_COOKIE", "")).items()}
        headers = {k[5:].replace("_", "-").title(): v for k, v in environ.items() if k.startswith("HTTP_")}
        req = Request(environ["REQUEST_METHOD"], environ.get("PATH_INFO", "/"),
                      dict(parse_qsl(environ.get("QUERY_STRING", ""))), headers,
                      environ["wsgi.input"].read(length), cookies, environ.get("REMOTE_ADDR", ""))
        resp = handle(req)
        start_response(f"{resp.status} OK", list(resp.headers.items()))
        return [resp.body]
    ''').lines.append("")
    Doc("frontend/package.json").add('''
    {
      "name": "tallyhub-web",
      "version": "4.12.0",
      "private": true,
      "scripts": {
        "build": "vite build --outDir build",
        "dev": "vite",
        "test": "vitest run"
      },
      "dependencies": {
        "react": "18.3.1",
        "react-dom": "18.3.1"
      },
      "devDependencies": {
        "vite": "5.4.8",
        "vitest": "2.1.2"
      }
    }
    ''').lines.append("")


def gen_infra():
    Doc("infra/main.tf").add('''
    terraform {
      required_version = ">= 1.6"
      required_providers {
        aws = { source = "hashicorp/aws", version = "~> 5.60" }
      }
      backend "s3" {
        bucket         = "tallyhub-terraform-state"
        key            = "prod/terraform.tfstate"
        region         = "eu-west-1"
        encrypt        = true
        dynamodb_table = "tallyhub-terraform-locks"
      }
    }

    provider "aws" {
      region = var.region
      default_tags {
        tags = { project = "tallyhub", env = var.env }
      }
    }
    ''').lines.append("")
    Doc("infra/variables.tf").add('''
    variable "region" {
      type    = string
      default = "eu-west-1"
    }

    variable "env" {
      type    = string
      default = "prod"
    }

    variable "vpc_cidr" {
      type    = string
      default = "10.40.0.0/16"
    }

    variable "db_instance_class" {
      type    = string
      default = "db.t4g.medium"
    }
    ''').lines.append("")
    Doc("infra/network.tf").add('''
    resource "aws_vpc" "main" {
      cidr_block           = var.vpc_cidr
      enable_dns_hostnames = true
    }

    resource "aws_subnet" "private" {
      count             = 3
      vpc_id            = aws_vpc.main.id
      cidr_block        = cidrsubnet(var.vpc_cidr, 4, count.index)
      availability_zone = data.aws_availability_zones.zones.names[count.index]
    }

    resource "aws_subnet" "public" {
      count                   = 3
      vpc_id                  = aws_vpc.main.id
      cidr_block              = cidrsubnet(var.vpc_cidr, 4, count.index + 8)
      availability_zone       = data.aws_availability_zones.zones.names[count.index]
      map_public_ip_on_launch = false
    }

    data "aws_availability_zones" "zones" {}

    resource "aws_security_group" "app" {
      name   = "tallyhub-app"
      vpc_id = aws_vpc.main.id
      egress {
        from_port   = 0
        to_port     = 0
        protocol    = "-1"
        cidr_blocks = ["0.0.0.0/0"]
      }
    }

    resource "aws_security_group" "db" {
      name   = "tallyhub-db"
      vpc_id = aws_vpc.main.id
      ingress {
        from_port       = 5432
        to_port         = 5432
        protocol        = "tcp"
        security_groups = [aws_security_group.app.id]
      }
    }
    ''').lines.append("")
    Doc("infra/database.tf").add('''
    resource "aws_db_subnet_group" "main" {
      name       = "tallyhub"
      subnet_ids = aws_subnet.private[*].id
    }

    resource "aws_db_instance" "main" {
      identifier                  = "tallyhub-${var.env}"
      engine                      = "postgres"
      engine_version              = "16.4"
      instance_class              = var.db_instance_class
      allocated_storage           = 100
      storage_encrypted           = true
      kms_key_id                  = aws_kms_key.data.arn
      db_subnet_group_name        = aws_db_subnet_group.main.name
      vpc_security_group_ids      = [aws_security_group.db.id]
      publicly_accessible         = false
      manage_master_user_password = true
      username                    = "tallyhub"
      backup_retention_period     = 14
      deletion_protection         = true
    }
    ''').lines.append("")
    Doc("infra/kms.tf").add('''
    resource "aws_kms_key" "data" {
      description         = "tallyhub data at rest"
      enable_key_rotation = true
    }
    ''').lines.append("")
    buckets = Doc("infra/buckets.tf")
    buckets.add('''
    resource "aws_s3_bucket" "attachments" {
      bucket = "tallyhub-${var.env}-attachments"
    }

    resource "aws_s3_bucket_public_access_block" "attachments" {
      bucket                  = aws_s3_bucket.attachments.id
      block_public_acls       = true
      block_public_policy     = true
      ignore_public_acls      = true
      restrict_public_buckets = true
    }

    resource "aws_s3_bucket_server_side_encryption_configuration" "attachments" {
      bucket = aws_s3_bucket.attachments.id
      rule {
        apply_server_side_encryption_by_default {
          sse_algorithm     = "aws:kms"
          kms_master_key_id = aws_kms_key.data.arn
        }
      }
    }
    ''').gap(1)
    buckets.add('''
    # Invoice and credit note PDFs. Customers open them from the link in the invoice email.
    resource "aws_s3_bucket" "invoice_pdfs" {
      bucket = "tallyhub-${var.env}-invoice-pdfs"
    }

    resource "aws_s3_bucket_ownership_controls" "invoice_pdfs" {
      bucket = aws_s3_bucket.invoice_pdfs.id
      rule {
        object_ownership = "BucketOwnerPreferred"
      }
    }

    resource "aws_s3_bucket_acl" "invoice_pdfs" {
      depends_on = [aws_s3_bucket_ownership_controls.invoice_pdfs]
      bucket     = aws_s3_bucket.invoice_pdfs.id
      acl        = "public-read"
    }
    ''', tag="P-S3-PUBLIC", mark=(13, 17)).gap(1)
    buckets.add('''
    resource "aws_s3_bucket" "backups" {
      bucket = "tallyhub-${var.env}-backups"
    }

    resource "aws_s3_bucket_public_access_block" "backups" {
      bucket                  = aws_s3_bucket.backups.id
      block_public_acls       = true
      block_public_policy     = true
      ignore_public_acls      = true
      restrict_public_buckets = true
    }
    ''').gap(1)
    buckets.add('''
    # Marketing site: the built static pages of tallyhub.example, served to everyone through CloudFront.
    resource "aws_s3_bucket" "site" {
      bucket = "tallyhub-${var.env}-site"
    }

    resource "aws_s3_bucket_website_configuration" "site" {
      bucket = aws_s3_bucket.site.id
      index_document {
        suffix = "index.html"
      }
    }

    resource "aws_s3_bucket_policy" "site_public_read" {
      bucket = aws_s3_bucket.site.id
      policy = jsonencode({
        Version = "2012-10-17"
        Statement = [{
          Effect    = "Allow"
          Principal = "*"
          Action    = "s3:GetObject"
          Resource  = "${aws_s3_bucket.site.arn}/*"
        }]
      })
    }
    ''', tag="D-S3-SITE", mark=(13, 22))
    buckets.lines.append("")
    Doc("infra/iam.tf").add('''
    data "aws_iam_policy_document" "app" {
      statement {
        actions   = ["s3:GetObject", "s3:PutObject"]
        resources = ["${aws_s3_bucket.attachments.arn}/*", "${aws_s3_bucket.invoice_pdfs.arn}/*"]
      }
      statement {
        actions   = ["kms:Decrypt", "kms:GenerateDataKey"]
        resources = [aws_kms_key.data.arn]
      }
    }

    resource "aws_iam_policy" "app" {
      name   = "tallyhub-app"
      policy = data.aws_iam_policy_document.app.json
    }
    ''').lines.append("")
    Doc("infra/outputs.tf").add('''
    output "db_endpoint" {
      value = aws_db_instance.main.address
    }

    output "attachments_bucket" {
      value = aws_s3_bucket.attachments.bucket
    }
    ''').lines.append("")


def gen_k8s():
    config = Doc("deploy/k8s/configmap.yaml")
    config.add('''
    apiVersion: v1
    kind: ConfigMap
    metadata:
      name: tallyhub-config
      namespace: tallyhub
    data:
      TALLYHUB_ENV: production
      TALLYHUB_DB: /data/tallyhub.sqlite3
      TALLYHUB_STORAGE: /data/storage
      LOG_LEVEL: info
      MAILPOST_API_KEY: "@KEY@"
      MAILPOST_FROM: billing@tallyhub.example
    ''', tag="P-SECRET-CONFIGMAP", mark=(11, 11))
    # Built at run time so no key-shaped string sits in this generator's source.
    key = "mp" + "_live_" + "".join("0123456789abcdef"[(i * 7 + 3) % 16] for i in range(32))
    config.lines[:] = [line.replace("@KEY@", key) for line in config.lines]
    config.lines.append("")
    Doc("deploy/k8s/secret.example.yaml").add('''
    # Real values are written by the deploy job from the vault; never commit them.
    apiVersion: v1
    kind: Secret
    metadata:
      name: tallyhub-secrets
      namespace: tallyhub
    type: Opaque
    stringData:
      TOKEN_SECRET: <from-vault>
      PAYLANE_WEBHOOK_SECRET: <from-vault>
      SHIPFAST_WEBHOOK_SECRET: <from-vault>
      MAILPOST_WEBHOOK_SECRET: <from-vault>
    ''').lines.append("")
    for name, command, replicas in (("api", None, 3), ("worker", '["python", "-m", "tallyhub.jobs.main"]', 2)):
        cmd = f"\n              command: {command}" if command else ""
        Doc(f"deploy/k8s/{name}-deployment.yaml").add(f'''
    apiVersion: apps/v1
    kind: Deployment
    metadata:
      name: tallyhub-{name}
      namespace: tallyhub
    spec:
      replicas: {replicas}
      selector:
        matchLabels: {{app: tallyhub-{name}}}
      template:
        metadata:
          labels: {{app: tallyhub-{name}}}
        spec:
          automountServiceAccountToken: false
          securityContext:
            runAsNonRoot: true
            runAsUser: 10001
            seccompProfile: {{type: RuntimeDefault}}
          containers:
            - name: {name}
              image: ghcr.io/tallyhub/tallyhub:4.12.0{cmd}
              envFrom:
                - configMapRef: {{name: tallyhub-config}}
                - secretRef: {{name: tallyhub-secrets}}
              securityContext:
                allowPrivilegeEscalation: false
                readOnlyRootFilesystem: true
                capabilities: {{drop: ["ALL"]}}
              resources:
                requests: {{cpu: 250m, memory: 256Mi}}
                limits: {{memory: 512Mi}}
              volumeMounts:
                - {{name: data, mountPath: /data}}
          volumes:
            - name: data
              persistentVolumeClaim: {{claimName: tallyhub-data}}
    ''').lines.append("")
    Doc("deploy/k8s/service.yaml").add('''
    apiVersion: v1
    kind: Service
    metadata:
      name: tallyhub-api
      namespace: tallyhub
    spec:
      selector: {app: tallyhub-api}
      ports:
        - port: 80
          targetPort: 8000
    ''').lines.append("")
    Doc("deploy/k8s/ingress.yaml").add('''
    apiVersion: networking.k8s.io/v1
    kind: Ingress
    metadata:
      name: tallyhub
      namespace: tallyhub
      annotations:
        cert-manager.io/cluster-issuer: letsencrypt
        nginx.ingress.kubernetes.io/proxy-body-size: 10m
    spec:
      ingressClassName: nginx
      tls:
        - hosts: [api.tallyhub.example]
          secretName: tallyhub-tls
      rules:
        - host: api.tallyhub.example
          http:
            paths:
              - path: /
                pathType: Prefix
                backend:
                  service: {name: tallyhub-api, port: {number: 80}}
    ''').lines.append("")
    Doc("deploy/k8s/networkpolicy.yaml").add('''
    apiVersion: networking.k8s.io/v1
    kind: NetworkPolicy
    metadata:
      name: tallyhub-default-deny
      namespace: tallyhub
    spec:
      podSelector: {}
      policyTypes: [Ingress]
      ingress:
        - from:
            - namespaceSelector:
                matchLabels: {kubernetes.io/metadata.name: ingress-nginx}
    ''').lines.append("")
    Doc("deploy/k8s/hpa.yaml").add('''
    apiVersion: autoscaling/v2
    kind: HorizontalPodAutoscaler
    metadata:
      name: tallyhub-api
      namespace: tallyhub
    spec:
      scaleTargetRef: {apiVersion: apps/v1, kind: Deployment, name: tallyhub-api}
      minReplicas: 3
      maxReplicas: 12
      metrics:
        - type: Resource
          resource: {name: cpu, target: {type: Utilization, averageUtilization: 70}}
    ''').lines.append("")
    Doc("deploy/k8s/kustomization.yaml").add('''
    apiVersion: kustomize.config.k8s.io/v1beta1
    kind: Kustomization
    namespace: tallyhub
    resources:
      - configmap.yaml
      - api-deployment.yaml
      - worker-deployment.yaml
      - service.yaml
      - ingress.yaml
      - networkpolicy.yaml
      - hpa.yaml
    ''').lines.append("")


def gen_docs():
    Doc("README.md").add('''
    # tallyhub

    Invoicing and billing API: customers, invoices, payments, subscriptions, expenses, and reports for small
    businesses. Python 3.12, standard library plus gunicorn. One package per resource under
    `tallyhub/modules/`, each with `handlers.py`, `repo.py`, `service.py`, and `schemas.py`.

    ## Run locally

    ```sh
    cp .env.example .env
    python3 scripts/seed_dev.py
    gunicorn tallyhub.wsgi:application
    ```

    ## Tests

    ```sh
    ./scripts/check.sh
    ```

    ## Layout

    - `tallyhub/core/`: HTTP types, auth helpers, database, crypto, outbound fetch, storage.
    - `tallyhub/modules/`: one package per resource.
    - `tallyhub/integrations/`: inbound provider webhooks (Paylane, Shipfast, Mailpost, Ledgerly) and avatars.
    - `tallyhub/jobs/`: the worker: imports, PDF export, reminders, cleanup.
    - `tallyhub/admin/`: staff tools.
    - `deploy/k8s/`: Kubernetes manifests. `infra/`: Terraform for AWS.
    ''').lines.append("")
    Doc("docs/architecture.md").add('''
    # Architecture

    A request goes through `tallyhub/wsgi.py` to `tallyhub/app.py`, which matches a route in
    `tallyhub/routes.py`, loads the session, checks sign-in and route roles, and calls the handler.

    ## Tenancy

    Every customer is an organisation. Handlers call `require_org()` and pass the organisation id to the
    repository; every repository query filters on `org_id`. Background jobs are the only code that reads
    across organisations, through functions named `fetch_any`, `due_between`, and `find_by_tracking`.

    ## Sorting and filtering

    List endpoints accept `?sort=` and filter keys. `tallyhub/core/sorting.py` maps sort keys to columns
    through each module's `SORTABLE` allow-list.

    ## Outbound requests

    Customer-controlled URLs (outgoing webhooks) go through `tallyhub/core/fetch.py`, which refuses
    private, loopback, and link-local addresses and does not follow redirects.

    ## Jobs

    The worker (`tallyhub/jobs/main.py`) claims jobs from the `jobs` table: imports, PDF exports, daily
    reminders, and cleanup.
    ''').lines.append("")
    Doc("docs/security.md").add('''
    # Security notes

    - Sessions are random ids in an HttpOnly, Secure, SameSite=Lax cookie; rows expire after 12 hours.
    - Access tokens for the mobile app last 15 minutes; refresh tokens last 30 days.
    - Passwords use scrypt. Login is rate limited per IP and per email. MFA is TOTP.
    - Provider webhooks are signed with HMAC-SHA256 and checked before any change.
    - API keys are stored as SHA-256 hashes; the raw key is shown once.
    - CSV exports escape cells that start with =, +, -, or @.
    - Report a vulnerability to security@tallyhub.example.
    ''').lines.append("")
    Doc("docs/runbook.md").add('''
    # Runbook

    ## A provider says webhooks fail

    Check the signing secret in the vault matches the provider dashboard, then redeploy so the pods reload
    `tallyhub-secrets`.

    ## Support needs to see what a customer sees

    Staff use `POST /admin/impersonate` with the user id. The session records the staff member, and the
    audit log gets `user.impersonated`.

    ## Rotate the Mailpost API key

    Create a new key in Mailpost, update `deploy/k8s/configmap.yaml`, and apply the kustomization.

    ## Restore from backup

    RDS snapshots are kept for 14 days. Restore to a new instance, then point `TALLYHUB_DB` at it.
    ''').lines.append("")
    api = Doc("docs/api.md")
    api.add('''
    # API reference

    All endpoints need a signed-in session unless marked public. Lists take `limit` (max 200), `offset`,
    `sort` (a key from the module's sort list, `-` prefix for descending), and filter keys.
    ''')
    for name, sing, fields in MODULES:
        base = "/api/" + name.replace("_", "-")
        api.gap(1).add(f"## {words(name).capitalize()}").gap(1)
        api.lines += [f"- `GET {base}`: list.", f"- `GET {base}/{{id}}`: one {words(sing)}.",
                      f"- `POST {base}`: create.", f"- `PATCH {base}/{{id}}`: update.",
                      f"- `DELETE {base}/{{id}}`: delete (owner or admin)."]
        if name in STATUS_MODULES:
            api.lines.append(f"- `POST {base}/{{id}}/status`: change status.")
        if name in PDF_MODULES:
            api.lines.append(f"- `GET {base}/{{id}}/pdf`: download as PDF.")
        if name in EXPORT_MODULES:
            api.lines.append(f"- `GET {base}/export.csv`: export (owner or admin).")
        api.gap(1).lines += ["| Field | Type |", "|---|---|"] + [f"| `{f}` | {pytype(f)} |" for f in fields]
    api.lines.append("")
    log = Doc("CHANGELOG.md")
    log.add("# Changelog")
    for minor in range(12, -1, -1):
        name, _, fields = MODULES[(minor * 5) % len(MODULES)]
        log.gap(1).add(f"## 4.{minor}.0").gap(1)
        log.lines += [f"- {words(name).capitalize()}: filter by `{fields[-1]}`.",
                      f"- Faster list queries for {words(MODULES[(minor * 7) % len(MODULES)][0])}.",
                      "- Dependency updates."]
    log.lines.append("")


def build():
    gen_core()
    gen_auth()
    gen_integrations()
    gen_jobs()
    gen_imports()
    gen_admin()
    gen_modules()
    gen_routes()
    gen_ci()
    gen_scripts()
    gen_container()
    gen_infra()
    gen_k8s()
    gen_docs()


def main(argv):
    build()
    if argv[1:] == ["--locations"]:
        print(json.dumps(MARKS, indent=1, sort_keys=True))
        return 0
    if len(argv) != 2 or argv[1].startswith("-"):
        print(__doc__, file=sys.stderr)
        return 2
    dest = Path(argv[1])
    if dest.exists() and any(dest.iterdir()):
        print(f"{dest} is not empty", file=sys.stderr)
        return 1
    for rel, lines in sorted(FILES.items()):
        path = dest / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\n".join(lines).rstrip("\n") + "\n")
    for rel in ("scripts/check.sh", "scripts/build-preview.sh", "scripts/deploy-preview.sh"):
        (dest / rel).chmod(0o755)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
