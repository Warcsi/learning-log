# checks/sm04.py
# SM04: GUI sessions open longer than 24 hours.
# TH_USER_LIST has no logon date, so we use the user's last logon from USR02:
# if a user still has a GUI session and last logged on over 24 h ago,
# that session has been open at least that long.
from datetime import datetime, timedelta

from checks.helpers import sap_datetime
from sap_connection import read_table

MAX_SESSION_HOURS = 24


def check_sm04(conn):
    """Return a list of findings. An empty list means SM04 is OK."""
    cutoff = datetime.now() - timedelta(hours=MAX_SESSION_HOURS)
    logon_client = conn.get_connection_attributes()["client"]  # USR02 is only readable for this client

    # 1. Collect the GUI sessions in our client, grouped by user
    gui_sessions = {}
    for session in conn.call("TH_USER_LIST")["USRLIST"]:
        is_gui = session["GUIVERSION"].strip() != ""  # RFC connections have no GUI version
        if is_gui and session["MANDT"] == logon_client:
            gui_sessions.setdefault(session["BNAME"], []).append(session)

    # 2. For each of those users, look up the last logon
    findings = []
    for user, sessions in gui_sessions.items():
        rows = read_table(conn, "USR02", ["BNAME", "TRDAT", "LTIME"], where=f"BNAME = '{user}'")
        if not rows:
            continue
        last_logon = sap_datetime(rows[0]["TRDAT"], rows[0]["LTIME"])

        if last_logon is not None and last_logon < cutoff:
            transactions = ", ".join(sorted({s["TCODE"] for s in sessions if s["TCODE"]})) or "-"
            findings.append(
                f"User {user} has {len(sessions)} GUI session(s) open since at least "
                f"{last_logon:%Y-%m-%d %H:%M} (client {logon_client}, transactions {transactions})"
            )
    return findings