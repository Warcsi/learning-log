# checks/stms.py
# STMS_IMPORT: imports into this system since the last business day that ended with errors.
# Source: table TPALOG (import history). TMS_TM_GET_HISTORY reads the same data,
# but it is not remote-enabled, so we read the table directly.
from checks.helpers import last_business_day, sap_date
from sap_connection import read_table

FIELDS = ["TRKORR", "TRTIME", "TARSYSTEM", "TRCLI", "TRSTEP", "RETCODE", "TRUSER"]
MIN_ERROR_CODE = 8   # return code 8 or higher = error (4 = warning, 0 = ok)
MAX_ROWS = 5000      # one row per transport and step: busy systems have many


def check_stms(conn):
    """Return a list of findings. An empty list means STMS_IMPORT is OK."""
    sid = conn.call("RFC_SYSTEM_INFO")["RFCSI_EXPORT"]["RFCSYSID"]
    since = sap_date(last_business_day()) + "000000"  # TRTIME includes the time of day

    rows = read_table(
        conn,
        "TPALOG",
        FIELDS,
        where=f"TRTIME >= '{since}' AND TARSYSTEM = '{sid}'",
        max_rows=MAX_ROWS,
    )

    findings = []
    for row in rows:
        return_code = int(row["RETCODE"] or 0)
        if return_code >= MIN_ERROR_CODE:
            findings.append(
                f"Transport {row['TRKORR']} failed with return code {return_code} "
                f"(client {row['TRCLI']}, step {row['TRSTEP']}, time {row['TRTIME']}, "
                f"user {row['TRUSER']})"
            )

    if len(rows) == MAX_ROWS:
        findings.append(f"Warning: import history hit the {MAX_ROWS}-row limit, results may be incomplete")

    return findings