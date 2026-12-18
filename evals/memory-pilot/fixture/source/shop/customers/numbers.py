_last_number = 0


def next_customer_number():
    global _last_number
    _last_number += 1
    return "C-{:06d}".format(_last_number)
