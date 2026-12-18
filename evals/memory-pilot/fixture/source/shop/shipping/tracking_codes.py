def new_tracking_code(now):
    """Tracking code for a parcel handed over at the given time."""
    return "TRK" + now.strftime("%Y%m%d%H%M%S")
