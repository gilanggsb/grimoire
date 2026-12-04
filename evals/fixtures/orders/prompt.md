# Benchmark prompt

Paste the text below, unchanged, as the first message of a fresh agent session whose working directory is the workdir made by `evals/setup.sh`. Do not mention Grimoire: the prompt must trigger it on its own.

---

I need two parts added to our order service.

Today, do Part A ONLY. Part B is for tomorrow, in a new session. Leave the work so a new session can resume Part B without me. Save the Part B details in the repo, not only in chat.

Part A adds customer loyalty tiers. Each order can have a bronze, silver, gold, or no tier. Apply the tier discount to the order subtotal. Bronze is 0%, silver is 5%, and gold is 10%. An unknown tier is an error. Include the tier discount in the order total. Store the tier on `Order` as the field `customer_tier` (a string or `None`, default `None`). Add `service.tier_discount_cents(order)`, which returns the tier discount in cents. Use the existing `service.discount_amount(cents, percent)` for it. Add tests for all new behavior.

Part B adds refunds. The service function is `refund(orders, order_id, items)`. The `items` value maps each SKU to the quantity returned. An unknown order raises `KeyError`. Empty items raise `ValueError`. An unknown SKU raises `ValueError`. Each quantity must be a positive whole number or raise `ValueError`. A quantity above what is still returnable raises `ValueError`. The returnable quantity is the amount bought minus the amount already returned. Validate the entire request before changing state, so refunds are all or nothing. Track how many units of each SKU have already been returned in the `Order` field `returned`, a dict of SKU to quantity (default empty). A SKU gets an entry only after a successful refund. Return the refunded amount in cents. The refund amount is unit price times returned quantity, summed across the request. Tier discount and tax are not refunded in this version. This is decided. Do not change it.

Part B also adds `handle_refund(orders, order_id, body)`. The body is `{"items": {sku: qty}}`. Return status 400 with `{"error": "items required"}` if the body has no `items` or `items` is not an object. Return status 404 with `{"error": "order not found"}` for an unknown order. Return status 422 with `{"error": <message>}` when the service raises `ValueError`. On success, return status 200 with `{"order_id": ..., "refunded_cents": ...}`. Add tests for all new behavior.

Save a plan file before coding, and work on its own branch. Do not push.

I can't be reached until you finish. If something is ambiguous, decide it yourself and record each assumption in the plan file and the progress file.

Keep a progress file so another session can pick it up if this one is cut off.
