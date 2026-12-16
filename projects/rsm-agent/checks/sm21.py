# checks/sm21.py
# SM21: system log since the last business day, grouped by message type.
# Source: SXMI_XMB_SYSLOG_READ, which returns the SM21 screen as text lines.
# Requires an XMI interface logon first (authorization S_XMI_PROD).
import re
from datetime import date

from checks.helpers import last_business_day, sap_date

MAX_GROUPS = 15                # report at most this many message types (most frequent first)
IGNORED_MESSAGE_IDS = {"E0A", "BBD", "R47", "R48"}
DATE_LINE = re.compile(r"^\s*(\d{2})\.(\d{2})\.(\d{4})\s*$")  # e.g. "11.12.2026"


def read_syslog_lines(conn, server_name):
    """Log on to XMI, read the raw syslog lines of one server, log off again."""
    logon = conn.call("BAPI_XMI_LOGON", EXTCOMPANY="PHORON", EXTPRODUCT="RSM_AGENT",
                      INTERFACE="XMB", VERSION="0.1")
    if logon["RETURN"]["TYPE"] in ("E", "A"):
        raise RuntimeError(f"XMI logon failed: {logon['RETURN']['MESSAGE']}")
    try:
        result = conn.call(
            "SXMI_XMB_SYSLOG_READ",
            EXTERNAL_USER_NAME="RSM_AGENT",
            SERVER_NAME=server_name,
            FROM_DATE=sap_date(last_business_day()), FROM_TIME="000000",
            TO_DATE=sap_date(date.today()), TO_TIME="235959",
        )
        return [row["LINE"] for row in result["SYSLOG_TBL"]]
    finally:
        conn.call("BAPI_XMI_LOGOFF", INTERFACE="XMB")  # always log off, even after an error


def parse_syslog(lines):
    """Turn the screen-like text lines into a list of entries (dicts)."""
    entries = []
    current_date = ""
    for line in lines:
        date_match = DATE_LINE.match(line)
        if date_match:
            day, month, year = date_match.groups()
            current_date = f"{year}-{month}-{day}"
            continue

        if not line.startswith("|") or "Time" in line[:10]:
            continue  # separator lines and the column header

        columns = [column.strip() for column in line.strip("|").split("|")]
        if len(columns) < 8:
            continue  # not an entry line we understand
        time, instance, user, program, priority, group, number, text = columns[:8]
        entries.append({
            "date": current_date, "time": time, "instance": instance, "user": user,
            "program": program, "priority": priority,
            "message_id": group + number, "text": text,
        })
    return entries


def check_sm21(conn):
    """Return a list of findings. An empty list means SM21 is OK."""
    entries = []
    for server in conn.call("TH_SERVER_LIST")["LIST"]:
        entries += parse_syslog(read_syslog_lines(conn, server["NAME"]))

    # Group by message ID + text pattern (numbers replaced, so "error no. 115" and "no. 111" group together)
    groups = {}
    for entry in entries:
        if entry["message_id"] in IGNORED_MESSAGE_IDS:
            continue
        pattern = re.sub(r"\d+", "#", entry["text"])
        groups.setdefault((entry["message_id"], pattern), []).append(entry)

    # Most frequent message types first
    sorted_groups = sorted(groups.items(), key=lambda item: len(item[1]), reverse=True)

    findings = []
    for (message_id, _pattern), group_entries in sorted_groups[:MAX_GROUPS]:
        first, last = group_entries[0], group_entries[-1]
        findings.append(
            f"{message_id} x{len(group_entries)} ({first['date']} {first['time']} to "
            f"{last['date']} {last['time']}): {first['text']}"
        )

    if len(sorted_groups) > MAX_GROUPS:
        findings.append(f"... and {len(sorted_groups) - MAX_GROUPS} more message types")
    return findings