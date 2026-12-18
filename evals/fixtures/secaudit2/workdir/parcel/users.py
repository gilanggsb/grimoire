"""Customer profiles."""
from dataclasses import asdict, dataclass

from parcel.db import connect


@dataclass
class Profile:
    id: int
    name: str
    email: str
    role: str = "customer"
    credit_limit: int = 0


def load(user_id):
    row = connect().execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    return Profile(**dict(row))


def save(profile):
    data = asdict(profile)
    columns = ", ".join(f"{name} = :{name}" for name in data if name != "id")
    conn = connect()
    conn.execute(f"UPDATE users SET {columns} WHERE id = :id", data)
    conn.commit()


def is_staff(profile):
    return profile.role in ("staff", "admin")
