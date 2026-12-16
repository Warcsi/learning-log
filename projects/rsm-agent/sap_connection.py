# sap_connection.py
# Everything needed to talk to SAP: SDK setup, reading the config, logging on.
# Every other file imports from here, so this setup exists only once.

import os
from getpass import getpass
from pathlib import Path
import keyring
import yaml

# --- SDK setup: runs once, the first time any file imports this module ---
PROJECT_DIR = Path(__file__).resolve().parent       # the project root (this file's folder)
SDK_LIB = PROJECT_DIR / "nwrfcsdk" / "lib"

os.environ["SAPNWRFC_HOME"] = str(SDK_LIB.parent)    # tells pyrfc where the SDK is
os.add_dll_directory(str(SDK_LIB))                   # lets Python find sapnwrfc.dll at import
os.environ["PATH"] = str(SDK_LIB) + os.pathsep + os.environ["PATH"]  # lets the SDK find its ICU DLLs

from pyrfc import Connection  # only after the SDK lines above

CONFIG_FILE = PROJECT_DIR / "systems.yaml"


def load_config():
    """Read systems.yaml and return it as a dictionary."""
    with open(CONFIG_FILE) as file:
        return yaml.safe_load(file)


def read_table(conn, table, fields, where="", max_rows=500):
    """Read rows from an SAP table with RFC_READ_TABLE.

    Returns a list of dictionaries, one per row: {"FIELDNAME": "value", ...}.
    - fields: only the columns you need (together max. 512 characters per row)
    - where:  optional filter, e.g. "STATUS = 'A'" (max. 72 characters)
    - max_rows: safety limit, so a huge table can't flood the result
    """
    result = conn.call(
        "RFC_READ_TABLE",
        QUERY_TABLE=table,
        DELIMITER="|",
        FIELDS=[{"FIELDNAME": name} for name in fields],
        OPTIONS=[{"TEXT": where}] if where else [],
        ROWCOUNT=max_rows,
    )

    rows = []
    for line in result["DATA"]:
        values = [value.strip() for value in line["WA"].split("|")]
        rows.append(dict(zip(fields, values)))
    return rows

def connect(system_name, system_info):
    """Log on to one system and return the open connection.
    The password comes from Windows Credential Manager (stored once with: keyring set)."""
    service = f"rsm-agent/{system_name}"
    password = keyring.get_password(service, system_info["user"])
    if password is None:
        raise RuntimeError(
            f"No password stored for {system_name}. Run once: "
            f"uv run keyring set {service} {system_info['user']}"
        )

    return Connection(
        ashost=system_info["ashost"],
        sysnr=system_info["sysnr"],
        client=system_info["client"],
        user=system_info["user"],
        passwd=password,
        lang=system_info["lang"],
    )