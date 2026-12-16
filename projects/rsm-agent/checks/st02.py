# checks/st02.py
# ST02: buffers with 100,000 swaps or more (counted since the last restart).
# Source: function module SAPTUNE_GET_SUMMARY_STATISTIC (the data behind ST02).
MAX_SWAPS = 100_000  # rule from docs/rsm-rules.md: "ab 100000"


def check_st02(conn):
    """Return a list of findings. An empty list means ST02 is OK."""
    findings = []
    servers = conn.call("TH_SERVER_LIST")["LIST"]

    for server in servers:
        server_name = server["NAME"]
        result = conn.call("SAPTUNE_GET_SUMMARY_STATISTIC", DESTINATION=server_name)

        # The module reports its own problems in RFC_ERROR, without raising an error
        if result["RFC_ERROR"].strip():
            findings.append(f"Could not read buffer statistics on {server_name}: {result['RFC_ERROR']}")
            continue

        since = f"{result['STARTUP_DATE']} {result['STARTUP_TIME']}"
        for buffer in result["BUFFER_STATISTIC_64"]:
            swaps = int(buffer["SWAP"])
            if swaps >= MAX_SWAPS:
                findings.append(
                    f"Buffer {buffer['NAME'].strip()} on {server_name}: {swaps:,} swaps since startup "
                    f"({since}), hit ratio {buffer['HITRATIO']}%"
                )
    return findings