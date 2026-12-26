import { useNavigate, useSearchParams } from "react-router-dom";
import { signUp, verifyEmail } from "../auth/signup";

export function SignupPage() {
  const navigate = useNavigate();
  async function onSubmit(form: FormData) {
    const email = String(form.get("email"));
    await signUp(email, String(form.get("password")));
    navigate(`/verify?email=${encodeURIComponent(email)}`);
  }
  return (
    <main>
      <h1>Create account</h1>
      <form action={onSubmit}>
        <label>Email <input name="email" type="email" autoComplete="email" /></label>
        <label>Password <input name="password" type="password" autoComplete="new-password" /></label>
        <button>Create account</button>
      </form>
    </main>
  );
}

export function VerifyPage() {
  const navigate = useNavigate();
  const [params] = useSearchParams();
  async function onSubmit(form: FormData) {
    await verifyEmail(params.get("email") ?? "", String(form.get("code")));
    navigate("/projects");
  }
  return (
    <main>
      <h1>Check your email</h1>
      <p>We sent a 6-digit code. It works for 10 minutes.</p>
      <form action={onSubmit}>
        <label>Code <input name="code" inputMode="numeric" autoComplete="one-time-code" /></label>
        <button>Verify</button>
      </form>
    </main>
  );
}
