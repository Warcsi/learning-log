# checks/sm13.py
# SM13: report update requests that failed or are stuck.
# Source: table VBHDR. Processed updates are deleted from it, so whatever stays is suspicious.

from datetime import datetime, timedelta

from sap_connection import read_table

# --- the rule ---
FIELDS = ["VBKEY", "VBMANDT", "VBUSR", "VBTCODE", "VBREPORT", "VBDATE", "VBRC", "VBSTATE"]
MAX_AGE_MINUTES = 60  # an update with no error, older than this, counts as stuck


def parse_vbdate(raw):
    """Turn VBDATE 'YYYYMMDDHHMMSS' into a datetime. Returns None if the format is unexpected."""
    try:
        return datetime.strptime(raw[:14], "%Y%m%d%H%M%S")
    except ValueError:
        return None


def check_sm13(conn):
    """Return a list of findings. An empty list means SM13 is OK."""
    findings = []
    stuck_before = datetime.now() - timedelta(minutes=MAX_AGE_MINUTES)

    for row in read_table(conn, "VBHDR", FIELDS):
        return_code = int(row["VBRC"] or 0)
        created = parse_vbdate(row["VBDATE"])

        if return_code != 0:
            problem = f"failed (return code {return_code})"
        elif created is None or created < stuck_before:
            problem = "not processed for over an hour"
        else:
            continue  # recent and no error: probably still being processed

        findings.append(
            f"Update {problem}: client {row['VBMANDT']}, user {row['VBUSR']}, "
            f"transaction {row['VBTCODE'] or '-'}, program {row['VBREPORT'] or '-'}, "
            f"time {row['VBDATE']}, state {row['VBSTATE']}, key {row['VBKEY']}"
        )

    return findings