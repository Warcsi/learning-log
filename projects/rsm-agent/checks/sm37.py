# checks/sm37.py
# SM37: jobs canceled since the last business day.
# Source: table TBTCO, STATUS 'A' = canceled (abgebrochen).
from checks.helpers import last_business_day, sap_date
from sap_connection import read_table

FIELDS = ["JOBNAME", "JOBCOUNT", "SDLUNAME", "ENDDATE", "ENDTIME"]


def check_sm37(conn):
    """Return a list of findings. An empty list means SM37 is OK."""
    since = sap_date(last_business_day())
    rows = read_table(conn, "TBTCO", FIELDS, where=f"STATUS = 'A' AND ENDDATE >= '{since}'")

    findings = []
    for row in rows:
        findings.append(
            f"Job {row['JOBNAME']} canceled on {row['ENDDATE']} at {row['ENDTIME']} "
            f"(scheduled by {row['SDLUNAME']}, job count {row['JOBCOUNT']})"
        )
    return findings