import { redirect, type LoaderFunctionArgs } from "react-router-dom";
import { currentUser, projectRole } from "./session";

export async function requireAuth() {
  const user = await currentUser();
  if (!user) {
    return redirect("/login");
  }
  return user;
}

export function requireRole(role: "admin" | "member") {
  return async ({ params }: LoaderFunctionArgs) => {
    const user = await currentUser();
    if (!user) {
      return redirect("/login");
    }
    const actual = await projectRole(user.id, params.projectId!);
    if (actual !== role) {
      throw new Response("Forbidden", { status: 403 });
    }
    return user;
  };
}
