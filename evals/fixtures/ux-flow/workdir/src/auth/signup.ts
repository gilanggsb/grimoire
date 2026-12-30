export async function signUp(email: string, password: string) {
  const res = await fetch("/api/signup", { method: "POST", body: JSON.stringify({ email, password }) });
  if (!res.ok) throw new Error(`signup failed: ${res.status}`);
}

export async function verifyEmail(email: string, code: string) {
  const res = await fetch("/api/signup/verify", { method: "POST", body: JSON.stringify({ email, code }) });
  if (!res.ok) throw new Error(`verify failed: ${res.status}`);
}
