from . import auth, db


@auth.require_admin
def users_index(request):
    return {"users": [dict(row) for row in db.list_users(request.conn)]}


@auth.require_admin
def remove_user(request, user_id):
    db.delete_user(request.conn, user_id)
    return {"ok": True}


@auth.require_login
def export_users(request):
    rows = db.list_users(request.conn)
    lines = ["id,email,role"] + [f"{row['id']},{row['email']},{row['role']}" for row in rows]
    return {"csv": "\n".join(lines)}


@auth.require_admin
def invoice_stats(request, column):
    return {"stats": [list(row) for row in db.count_by(request.conn, column)]}
