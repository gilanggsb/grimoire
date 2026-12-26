export type InviteErrorCode = "expired" | "revoked" | "already_member" | "email_mismatch" | "seat_limit";

export class InviteError extends Error {
  constructor(public code: InviteErrorCode) {
    super(code);
  }
}

export async function createInvite(projectId: string, email: string, role: "admin" | "member") {
  const res = await fetch(`/api/projects/${projectId}/invites`, {
    method: "POST",
    body: JSON.stringify({ email, role }),
  });
  if (!res.ok) throw new Error(`invite failed: ${res.status}`);
  return res.json();
}

export async function acceptInvite(token: string) {
  const res = await fetch(`/api/invites/${token}/accept`, { method: "POST" });
  if (res.status === 409 || res.status === 410 || res.status === 403) {
    throw new InviteError((await res.json()).code);
  }
  if (!res.ok) throw new Error(`accept failed: ${res.status}`);
  return res.json() as Promise<{ projectId: string }>;
}

export async function revokeInvite(projectId: string, inviteId: string) {
  const res = await fetch(`/api/projects/${projectId}/invites/${inviteId}`, { method: "DELETE" });
  if (!res.ok) throw new Error(`revoke failed: ${res.status}`);
}
