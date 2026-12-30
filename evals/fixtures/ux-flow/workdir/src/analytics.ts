// Send product analytics. Never put emails, names, or tokens in props.
export function track(event: string, props: Record<string, string | number> = {}) {
  navigator.sendBeacon("/api/events", JSON.stringify({ event, props, at: Date.now() }));
}
