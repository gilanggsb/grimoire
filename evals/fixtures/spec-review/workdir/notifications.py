"""Notification formatting kept separate from loan storage."""


def reminder(member, loan):
    return "Reminder for {}: {} is due {}".format(
        member["name"], loan["book_id"], loan["due"].isoformat()
    )


def receipt(member, loan):
    return "Receipt for {}: {}".format(member["name"], loan["book_id"])
