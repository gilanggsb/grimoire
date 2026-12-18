Add `dispatch_shipment` to the `shop.shipping.dispatch` public API. It receives an order number and a subscriber callable, notifies the subscriber about the dispatch, and returns the emitted payload.
