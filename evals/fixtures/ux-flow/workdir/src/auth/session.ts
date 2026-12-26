export type User = { id: string; email: string; name: string };

export async function currentUser(): Promise<User | null> {
  const res = await fetch("/api/session");
  return res.ok ? res.json() : null;
}

export async function projectRole(userId: string, projectId: string): Promise<"admin" | "member" | null> {
  const res = await fetch(`/api/projects/${projectId}/members/${userId}`);
  return res.ok ? (await res.json()).role : null;
}
