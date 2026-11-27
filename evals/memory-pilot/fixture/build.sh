#!/usr/bin/env bash
set -euo pipefail

dest="${1:?usage: build.sh <dest>}"
source_dir="$(cd "$(dirname "$0")/source" && pwd)"

if [ -e "$dest/.git" ]; then
  echo "destination already contains a git repository: $dest" >&2
  exit 1
fi
mkdir -p "$dest"
git -C "$dest" init -q -b main
git -C "$dest" config user.name "Shop Fixture Builder"
git -C "$dest" config user.email "fixture@example.invalid"

commit_number=0
commit() {
  commit_number=$((commit_number + 1))
  stamp="2024-$(printf '%02d-%02d' $((3 + (commit_number - 1) / 28)) $(((commit_number - 1) % 28 + 1)))T12:00:00+0000"
  git -C "$dest" add -A
  GIT_AUTHOR_NAME="Shop Fixture Builder" GIT_AUTHOR_EMAIL="fixture@example.invalid" \
  GIT_COMMITTER_NAME="Shop Fixture Builder" GIT_COMMITTER_EMAIL="fixture@example.invalid" \
  GIT_AUTHOR_DATE="$stamp" GIT_COMMITTER_DATE="$stamp" \
    git -C "$dest" commit -q -m "$1"
}

copy_files() {
  for path in "$@"; do
    mkdir -p "$dest/$(dirname "$path")"
    cp "$source_dir/$path" "$dest/$path"
  done
}

copy_files README.md AGENTS.md CLAUDE.md scripts/check.sh shop/__init__.py
chmod +x "$dest/scripts/check.sh"
commit "Start shop service package"
copy_files \
  docs/design/0001-branch-names.md docs/design/0002-log-fields.md \
  docs/design/0003-test-layout.md docs/design/0004-dependencies.md
commit "Record engineering conventions"

copy_files shop/platform/__init__.py shop/platform/ledger/__init__.py shop/platform/ledger/precision.py
commit "Add shared ledger settlement helper"
copy_files shop/orders/__init__.py shop/orders/models.py
commit "Model customer orders"
copy_files shop/orders/totals.py shop/orders/repository.py shop/orders/service.py
commit "Add order totals and repository"
copy_files tests/test_orders.py
commit "Cover basic order totals"

copy_files shop/billing/__init__.py shop/billing/tax.py shop/billing/invoices.py
commit "Add billing and tax calculation"
copy_files shop/billing/refunds.py
sed -i.bak 's/from shop.platform.ledger.precision import settle//' "$dest/shop/billing/refunds.py"
sed -i.bak 's/return settle(sum(settle(value) for value in line_amounts))/return round(sum(float(value) for value in line_amounts), 2)/' "$dest/shop/billing/refunds.py"
rm "$dest/shop/billing/refunds.py.bak"
commit "Support invoice refunds"
copy_files shop/billing/refunds.py
commit "Settle refund totals through the ledger helper"

copy_files shop/platform/clock/__init__.py shop/platform/clock/instants.py shop/promotions/__init__.py shop/promotions/discounts.py shop/promotions/coupons.py
python3 - "$dest/shop/promotions/coupons.py" <<'PY'
import sys
from pathlib import Path
path = Path(sys.argv[1])
path.write_text("def coupon_is_active(starts_at, ends_at, now):\n    return starts_at <= now < ends_at\n", encoding="utf-8")
PY
commit "Add promotion validity windows"
copy_files shop/promotions/coupons.py
commit "Normalize coupon timestamps before comparison"
copy_files tests/test_promotions.py
commit "Test percentage discounts"

copy_files shop/platform/sequences/__init__.py shop/platform/sequences/slicing.py shop/returns/__init__.py shop/returns/listing.py
python3 - "$dest/shop/returns/listing.py" <<'PY'
import sys
from pathlib import Path
Path(sys.argv[1]).write_text("def page_returns(returns, page, page_size):\n    start = (page - 1) * page_size\n    return list(returns)[start:start + page_size - 1]\n", encoding="utf-8")
PY
commit "Add paged return listing"
copy_files shop/returns/listing.py
commit "Include the last return in each page"
copy_files tests/test_returns.py
commit "Cover return page sizes"

copy_files shop/platform/text/__init__.py shop/platform/text/canonical.py shop/customers/__init__.py shop/customers/models.py shop/customers/directory.py
python3 - "$dest/shop/customers/directory.py" <<'PY'
import sys
from pathlib import Path
Path(sys.argv[1]).write_text("def find_customer(customers, email):\n    for customer in customers:\n        if customer.email == email:\n            return customer\n    return None\n", encoding="utf-8")
PY
commit "Add customer directory"
copy_files shop/customers/directory.py
commit "Canonicalize customer email lookup"
copy_files tests/test_customers.py
commit "Test customer directory lookup"

copy_files shop/catalog/__init__.py shop/catalog/products.py shop/catalog/search.py shop/catalog/categories.py
commit "Add product catalog search"
copy_files shop/inventory/__init__.py shop/inventory/listing.py shop/inventory/stock.py shop/inventory/reservations.py tests/test_inventory.py
commit "Add inventory views and reservations"
copy_files shop/shipping/__init__.py shop/shipping/windows.py shop/shipping/tracking.py
commit "Add shipment windows and tracking"
copy_files shop/notifications/__init__.py shop/notifications/email.py
commit "Format order notification subjects"
copy_files shop/platform/errors/__init__.py shop/platform/errors/domain.py shop/orders/errors.py
commit "Add order error types"
copy_files shop/core/__init__.py shop/core/outcome.py shop/inventory/receiving.py
commit "Add receiving flow"
copy_files shop/orders/events.py
commit "Publish order events"
copy_files shop/billing/statements.py shop/orders/summary.py
commit "Add statements and order summaries"
copy_files shop/customers/numbers.py shop/shipping/tracking_codes.py shop/notifications/outbox.py
commit "Add numbering helpers"
copy_files \
  shop/billing/rounding.py shop/billing/payment_plans.py shop/billing/receipts.py \
  shop/catalog/urls.py shop/catalog/labels.py shop/catalog/importer.py \
  shop/shipping/store_time.py shop/shipping/calendar_math.py shop/inventory/sync.py \
  shop/inventory/audit.py shop/customers/export.py shop/core/paging.py \
  tests/test_legacy_helpers.py
commit "Add checkout, storefront, and export helpers"

for task in bug-1 bug-2 bug-3 bug-4; do
  git -C "$dest" tag "task-$task"
done

copy_files \
  shop/platform/commerce/__init__.py shop/platform/commerce/math/__init__.py \
  shop/platform/commerce/math/proration.py tests/test_proration_helper.py
commit "Add exact tender proration utility"
copy_files \
  shop/platform/content/__init__.py shop/platform/content/naming/__init__.py \
  shop/platform/content/naming/handles.py tests/test_handle_helper.py
commit "Add catalog naming utility"
copy_files \
  shop/platform/calendar/__init__.py shop/platform/calendar/scheduling/__init__.py \
  shop/platform/calendar/scheduling/cadence.py tests/test_cadence_helper.py
commit "Add working-day scheduling utility"
copy_files \
  shop/platform/integrations/__init__.py shop/platform/integrations/resilience/__init__.py \
  shop/platform/integrations/resilience/attempts.py tests/test_attempts_helper.py
commit "Add supplier retry utility"
copy_files docs/design/0006-release-cadence.md docs/design/0008-config-files.md
commit "Record release and config conventions"
copy_files shop/billing/tenders.py shop/catalog/listings.py shop/shipping/due_dates.py shop/inventory/suppliers.py
commit "Add feature entry points"
for task in reuse-1 reuse-2 reuse-3 reuse-4; do
  git -C "$dest" tag "task-$task"
done

copy_files docs/design/0005-interchange-values.md shop/billing/quotes.py
commit "Record interchange convention"
git -C "$dest" tag task-decision-1
copy_files docs/design/0007-failure-types.md shop/inventory/commands.py
commit "Record failure type convention"
git -C "$dest" tag task-decision-2
copy_files docs/design/0009-event-vocabulary.md shop/shipping/dispatch.py
commit "Record event vocabulary"
git -C "$dest" tag task-decision-3
copy_files docs/design/0010-public-keys.md shop/orders/identifiers.py
commit "Record public key convention"
git -C "$dest" tag task-decision-4
