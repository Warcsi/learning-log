# checks/sm35.py
# SM35: batch input sessions with errors, created since the last business day.
# Source: table APQI. QSTATE 'E' = session has errors.
from checks.helpers import last_business_day, sap_date
from sap_connection import read_table

FIELDS = ["GROUPID", "QID", "CREATOR", "CREDATE", "CRETIME", "QSTATE"]


def check_sm35(conn):
    """Return a list of findings. An empty list means SM35 is OK."""
    since = sap_date(last_business_day())
    rows = read_table(conn, "APQI", FIELDS, where=f"QSTATE = 'E' AND CREDATE >= '{since}'")

    findings = []
    for row in rows:
        findings.append(
            f"Batch input session {row['GROUPID']} has errors "
            f"(created {row['CREDATE']} {row['CRETIME']} by {row['CREATOR']}, queue ID {row['QID']})"
        )
    return findings