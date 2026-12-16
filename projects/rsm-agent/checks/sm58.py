# checks/sm58.py
# SM58: tRFC calls that failed or are stuck. No entry = no problem.
# Source: table ARFCSSTATE. Entries younger than MAX_AGE_MINUTES may still be processing.
from datetime import datetime, timedelta

from checks.helpers import sap_datetime
from sap_connection import read_table
from checks.helpers import last_business_day, sap_date, sap_datetime

FIELDS = ["ARFCSTATE", "ARFCDATUM", "ARFCUZEIT", "ARFCDEST", "ARFCFNAM",
          "ARFCUSER", "ARFCMSG", "ARFCRETRYS", "ARFCTCODE"]
MAX_AGE_MINUTES = 30
MAX_ROWS = 5000


def check_sm58(conn):
    """Return a list of findings. An empty list means SM58 is OK."""
    cutoff = datetime.now() - timedelta(minutes=MAX_AGE_MINUTES)
    since = sap_date(last_business_day())
    rows = read_table(conn, "ARFCSSTATE", FIELDS, where=f"ARFCDATUM >= '{since}'", max_rows=MAX_ROWS)

    # Group by (destination, state, message): one line per problem, not per call
    groups = {}
    for row in rows:
        created = sap_datetime(row["ARFCDATUM"], row["ARFCUZEIT"])
        if created is not None and created > cutoff:
            continue  # recent: probably still being processed
        key = (row["ARFCDEST"], row["ARFCSTATE"], row["ARFCMSG"])
        groups.setdefault(key, []).append(row)

    findings = []
    for (destination, state, message), calls in groups.items():
        oldest = min(call["ARFCDATUM"] + " " + call["ARFCUZEIT"] for call in calls)
        findings.append(
            f"{len(calls)} tRFC call(s) to {destination or '-'} in state {state}, "
            f"oldest {oldest}: {message or 'no message'}"
        )

    if len(rows) == MAX_ROWS:
        findings.append(f"Warning: SM58 hit the {MAX_ROWS}-row limit, results may be incomplete")
    return findings