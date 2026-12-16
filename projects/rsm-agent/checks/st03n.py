# checks/st03n.py
# ST03N: average dialog response time of the last business day must be <= 1000 ms.
# Source: function module SWNC_COLLECTOR_GET_AGGREGATES (the data behind ST03N).
# Average = sum of RESPTI / sum of COUNT over all dialog rows in TASKTIMES.
from checks.helpers import last_business_day, sap_date

MAX_AVG_MS = 1000
DIALOG = b"\x01"  # TASKTYPE is one byte; 01 = dialog


def check_st03n(conn):
    """Return a list of findings. An empty list means ST03N is OK."""
    sid = conn.call("RFC_SYSTEM_INFO")["RFCSI_EXPORT"]["RFCSYSID"]
    day = last_business_day()

    result = conn.call(
        "SWNC_COLLECTOR_GET_AGGREGATES",
        COMPONENT="TOTAL",       # all application servers together
        ASSIGNDSYS=sid,
        PERIODTYPE="D",          # one day
        PERIODSTRT=sap_date(day),
    )

    dialog_rows = [row for row in result["TASKTIMES"] if row["TASKTYPE"] == DIALOG]
    steps = sum(int(row["COUNT"]) for row in dialog_rows)
    total_time = sum(int(row["RESPTI"]) for row in dialog_rows)

    if steps == 0:
        return [f"No dialog steps found for {day}: workload data may be missing (collector job running?)"]

    average_ms = total_time / steps
    if average_ms > MAX_AVG_MS:
        return [f"Average dialog response time on {day} was {average_ms:,.0f} ms "
                f"(limit {MAX_AVG_MS} ms, {steps:,} dialog steps)"]
    return []