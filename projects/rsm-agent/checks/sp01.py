# checks/sp01.py
# SP01: output requests with problems or errors since the last business day.
# Source: table TSP02. Uses the problem/error counters, so no status code meanings are needed.
from checks.helpers import last_business_day, sap_date
from sap_connection import read_table

FIELDS = ["PJIDENT", "PJNUMMER", "PJDEST", "PJOWNER", "PJCLIENT",
          "PJCREATIME", "PJFINASERR", "PJFINAHERR", "PJSTATUS"]


def check_sp01(conn):
    """Return a list of findings. An empty list means SP01 is OK."""
    since = sap_date(last_business_day())
    # Filter in SAP: only requests with problems or errors (keeps the result small)
    rows = read_table(conn, "TSP02", FIELDS, where="PJFINASERR > 0 OR PJFINAHERR > 0")

    findings = []
    for row in rows:
        if row["PJCREATIME"][:8] < since:
            continue  # older than the last business day: not today's problem

        findings.append(
            f"Spool {row['PJIDENT']}/{row['PJNUMMER']} to device {row['PJDEST']} "
            f"has {row['PJFINASERR']} problem(s) and {row['PJFINAHERR']} error(s) "
            f"(owner {row['PJOWNER']}, client {row['PJCLIENT']}, created {row['PJCREATIME'][:14]}, "
            f"status {row['PJSTATUS']})"
        )
    return findings