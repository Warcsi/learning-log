# checks/sm50.py
# SM50: report work processes that run longer than allowed.
# Rule (docs/rsm-rules.md): types BTC, DIA, UPD, SPO must not run longer than 1000 seconds.

# --- the rule, as constants: change it here, nowhere else ---
# Work-process types as numbers (WP_ITYPE), because the names depend on the logon language:
# background is "BTC" in German but "BGD" in English.
# 1 = DIA, 2 = UPD, 4 = BTC/BGD, 5 = SPO   (6 = UP2, not checked)
CHECKED_TYPES = {1, 2, 4, 5}
MAX_SECONDS = 1000  # TEST: set back to 1000 after the test


def check_sm50(conn):
    """Return a list of findings. An empty list means SM50 is OK."""
    findings = []

    # 1. Ask SAP which application servers exist (the data behind SM51)
    servers = conn.call("TH_SERVER_LIST")["LIST"]

    # 2. For each server, get its work processes (the data behind SM50)
    for server in servers:
        server_name = server["NAME"]
        wplist = conn.call("TH_WPINFO", SRVNAME=server_name)["WPLIST"]

        # 3. Check each work process against the rule
        for wp in wplist:
           # print(wp["WP_TYP"], repr(wp["WP_ELTIME"]), wp["WP_REPORT"])  

            wp_type = int(wp["WP_ITYPE"])       # number, same in every language
            seconds = int(wp["WP_ELTIME"] or 0)  # text like '    0', empty means 0

            if wp_type in CHECKED_TYPES and seconds > MAX_SECONDS:
                findings.append(
                    f"{wp['WP_TYP']} process on {server_name} running {seconds}s "
                    f"(user {wp['WP_BNAME']}, program {wp['WP_REPORT']})"
                )

    return findings