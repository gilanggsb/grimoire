CREATE TABLE orders (
    id            BIGSERIAL PRIMARY KEY,
    number        TEXT        NOT NULL UNIQUE,
    customer_name TEXT        NOT NULL,
    note          TEXT,
    status        TEXT        NOT NULL CHECK (status IN ('pending', 'paid', 'shipped', 'cancelled')),
    total         BIGINT      NOT NULL,
    due_date      DATE,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX orders_status_idx ON orders (status);
