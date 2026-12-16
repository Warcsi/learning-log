# checks/st22.py
# ST22: runtime errors (dumps) since the last business day, grouped by error type.
# Source: view SNAP_BEG (dump headers). The table SNAP itself can't be read with RFC_READ_TABLE.
from checks.helpers import last_business_day, sap_date
from sap_connection import read_table

FIELDS = ["DATUM", "UZEIT", "AHOST", "UNAME", "MANDT", "SEQNO", "FLIST"]


def parse_flist(flist):
    """FLIST packs dump details as <2-char tag><3-digit length><value>, repeated.
    Example: 'FC008TIME_OUTAP...' -> {'FC': 'TIME_OUT', 'AP': ...}
    FC = error name. If the format is different, returns what it could read."""
    fields = {}
    pos = 0
    while pos + 5 <= len(flist):
        tag = flist[pos:pos + 2]
        length_text = flist[pos + 2:pos + 5]
        if not length_text.isdigit():
            break  # not the expected format: stop
        length = int(length_text)
        fields[tag] = flist[pos + 5:pos + 5 + length]
        pos += 5 + length
    return fields


def check_st22(conn):
    """Return a list of findings. An empty list means ST22 is OK."""
    since = sap_date(last_business_day())
    rows = read_table(conn, "SNAP_BEG", FIELDS, where=f"SEQNO = '000' AND DATUM >= '{since}'", max_rows=2000)

    # Group the dumps by error name: {"TIME_OUT": [row, row, ...], ...}
    groups = {}
    for row in rows:
        error = parse_flist(row["FLIST"]).get("FC", "unknown error")
        groups.setdefault(error, []).append(row)

    findings = []
    for error, dumps in groups.items():
        users = sorted({dump["UNAME"] for dump in dumps})
        last = max(dump["DATUM"] + " " + dump["UZEIT"] for dump in dumps)
        findings.append(f"{error}: {len(dumps)} dump(s), users {', '.join(users)}, last at {last}")
    return findings