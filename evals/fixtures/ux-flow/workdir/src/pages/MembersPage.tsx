import { useLoaderData } from "react-router-dom";

type Member = { id: string; name: string; role: "admin" | "member" };

export function MembersPage() {
  const members = useLoaderData() as Member[];
  return (
    <main>
      <h1>Members</h1>
      <ul>
        {members.map((m) => (
          <li key={m.id}>
            {m.name} <span>{m.role}</span>
          </li>
        ))}
      </ul>
    </main>
  );
}
