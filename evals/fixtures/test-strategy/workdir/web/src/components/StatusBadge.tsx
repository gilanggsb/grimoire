// Shared badge for an order's status. Used by the order list, order detail, the customer page, and the print view.
type Status = "pending" | "paid" | "shipped" | "cancelled";

const STYLES: Record<Status, { label: string; className: string }> = {
  pending: { label: "Pending", className: "badge badge--amber" },
  paid: { label: "Paid", className: "badge badge--green" },
  shipped: { label: "Shipped", className: "badge badge--blue" },
  cancelled: { label: "Cancelled", className: "badge badge--gray" },
};

export function StatusBadge({ status }: { status: Status }) {
  const style = STYLES[status];
  return <span className={style.className}>{style.label}</span>;
}
