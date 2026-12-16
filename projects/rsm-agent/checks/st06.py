# checks/st06.py
# ST06: operating system snapshot per application server.
# Rules: CPU idle >= 20%, no paging (page in/out = swapping), free memory must exist.
# Source: function module FILL_SNAPSHOT_DATA (the OS collector data behind ST06).
# Note: this is the current moment, not a daily average. File system space is not included.
MIN_IDLE_PERCENT = 20
MIN_FREE_MEM_PERCENT = 5  # "free memory must exist": below 5% counts as none (adjust if needed)


def check_st06(conn):
    """Return a list of findings. An empty list means ST06 is OK."""
    findings = []
    servers = conn.call("TH_SERVER_LIST")["LIST"]

    for server in servers:
        server_name = server["NAME"]
        result = conn.call("FILL_SNAPSHOT_DATA", LOCAL_REMOTE="LOCAL")

        cpu_rows = result["TF_CPU_ALL"]
        mem_rows = result["TF_MEM_ALL"]
        if not cpu_rows or not mem_rows:
            findings.append(f"No OS data from {server_name}: is the OS collector (saposcol / host agent) running?")
            continue

        cpu = cpu_rows[0]
        idle = int(cpu["IDLE_TOTAL"])
        if idle < MIN_IDLE_PERCENT:
            findings.append(
                f"CPU on {server_name} only {idle}% idle (limit {MIN_IDLE_PERCENT}%, "
                f"user {cpu['USR_TOTAL']}%, system {cpu['SYS_TOTAL']}%, {cpu['NBR_CPU']} CPUs)"
            )

        mem = mem_rows[0]
        pages_in, pages_out = int(mem["IN_PG_SEC"]), int(mem["OUT_PG_SEC"])
        if pages_in > 0 or pages_out > 0:
            findings.append(f"Paging on {server_name}: {pages_in} pages/s in, {pages_out} pages/s out (swapping)")

        physical = int(mem["PHYS_MEM"])
        free = int(mem["FREE_MEM"])
        free_percent = free / physical * 100 if physical else 0
        if free_percent < MIN_FREE_MEM_PERCENT:
            findings.append(
                f"Free memory on {server_name} is {free_percent:.1f}% "
                f"({free:,} of {physical:,} KB, limit {MIN_FREE_MEM_PERCENT}%)"
            )
    return findings