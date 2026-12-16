# checks/qrfc.py
# SMQ1 (outbound) and SMQ2 (inbound) qRFC queues. Entries = things aren't being processed.
# Both tables have the same columns, so one function handles both.
# Note: these tables are client-dependent; RFC_READ_TABLE only sees the logon client.
from datetime import datetime, timedelta

from checks.helpers import sap_datetime
from sap_connection import read_table

FIELDS = ["QNAME", "QSTATE", "DEST", "QRFCUSER", "QRFCFNAM", "QRFCDATUM", "QRFCUZEIT", "ERRMESS"]
MAX_AGE_MINUTES = 30
MAX_ROWS = 5000
# qRFC states that mean an error. READ / READY / RUNNING are normal processing.
ERROR_STATES = ["SYSFAIL", "CPICERR", "STOP", "WAITSTOP", "ANORETRY", "ARETRY"]


def check_queue_table(conn, table, only_errors=False):
    """Shared logic: group the entries of one qRFC table by queue name.
    only_errors=True: only report queues in an error state."""
    cutoff = datetime.now() - timedelta(minutes=MAX_AGE_MINUTES)

    where = ""
    if only_errors:
        state_list = ",".join(f"'{state}'" for state in ERROR_STATES)
        where = f"QSTATE IN ({state_list})"

    rows = read_table(conn, table, FIELDS, where=where, max_rows=MAX_ROWS)

    groups = {}
    for row in rows:
        created = sap_datetime(row["QRFCDATUM"], row["QRFCUZEIT"])
        if created is not None and created > cutoff:
            continue  # recent: probably still being processed
        groups.setdefault(row["QNAME"], []).append(row)

    findings = []
    for queue, entries in groups.items():
        states = ", ".join(sorted({entry["QSTATE"] for entry in entries}))
        oldest = min(entry["QRFCDATUM"] + " " + entry["QRFCUZEIT"] for entry in entries)
        errors = [entry["ERRMESS"] for entry in entries if entry["ERRMESS"]]
        message = errors[0] if errors else "no message"
        findings.append(
            f"Queue {queue} (destination {entries[0]['DEST'] or '-'}): {len(entries)} entries, "
            f"state {states}, oldest {oldest}: {message}"
        )

    if len(rows) == MAX_ROWS:
        findings.append(f"Warning: {table} hit the {MAX_ROWS}-row limit, results may be incomplete")
    return findings


def check_smq1(conn):
    """SMQ1: outbound queues, errors only (waiting BW delta queues are normal)."""
    return check_queue_table(conn, "TRFCQOUT", only_errors=True)


def check_smq2(conn):
    """SMQ2: inbound queues, every entry (rule: entries = not processed)."""
    return check_queue_table(conn, "TRFCQIN")