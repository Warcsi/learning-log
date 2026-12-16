# run_checks.py: runs every RSM check on every system in systems.yaml
from sap_connection import load_config, connect

from checks.registry import CHECKS

config = load_config()

for system_name, system_info in config["systems"].items():
    print(f"\n=== {system_name} ===")
    conn = connect(system_name, system_info)

    for check_name, check_function in CHECKS.items():
        try:
            findings = check_function(conn)
        except Exception as error:
            print(f"{check_name}: CHECK FAILED - {error}")
            continue  # report the broken check, then run the next one
        if not findings:
            print(f"{check_name}: OK")
        else:
            print(f"{check_name}: {len(findings)} finding(s)")
            for finding in findings:
                print(f"  - {finding}")

    conn.close()
