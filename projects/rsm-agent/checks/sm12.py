# checks/sm12.py
# SM12: lock entries older than one day.
# Source: function module ENQUEUE_READ (the data behind SM12).
from datetime import datetime, timedelta

MAX_AGE_HOURS = 24


def check_sm12(conn):
    """Return a list of findings. An empty list means SM12 is OK."""
    cutoff = datetime.now() - timedelta(hours=MAX_AGE_HOURS)
    # GCLIENT and GUNAME empty: locks of all clients and all users (the default is only your own user)
    locks = conn.call("ENQUEUE_READ", GCLIENT="", GUNAME="")["ENQ"]

    findings = []
    for lock in locks:
        try:
            locked_at = datetime.strptime(f"{lock['GTDATE']}{lock['GTTIME']}", "%Y%m%d%H%M%S")
        except ValueError:
            locked_at = None  # unexpected date format: report it, so nothing is hidden

        if locked_at is None or locked_at < cutoff:
            findings.append(
                f"Lock on {lock['GNAME']} ({lock['GARG'].strip()}) held by {lock['GUNAME']} "
                f"since {lock['GTDATE']} {lock['GTTIME']}, client {lock['GCLIENT']}, "
                f"transaction {lock['GTCODE'] or '-'}"
            )
    return findings