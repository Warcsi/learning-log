#Comments in code are relating to structure and for learning purposes of commands I had to learn
import os
from getpass import getpass
from pathlib import Path

import yaml

# --- Part 1: find the SDK ---

PROJECT_DIR = Path(__file__).resolve().parent #Main File 
SDK_LIB = PROJECT_DIR / "nwrfcsdk" / "lib"
#Path + __file__ gives the path of the current script, resolve() gives the absolute path, parent gives the folder containing the script, and then we append "nwrfcsdk/lib" to it.

os.environ["SAPNWRFC_HOME"] = str(SDK_LIB.parent) #Env Variable set for DLL read
os.add_dll_directory(str(SDK_LIB)) 
os.environ["PATH"] = str(SDK_LIB) + os.pathsep + os.environ["PATH"] #Set the PATH environment variable to include the SDK library directory, so that the system can find the necessary DLLs when loading pyrfc.

# --- Part 2: load pyrfc (only AFTER part 1) ---
from pyrfc import Connection

# --- Part 3: read the config ---
CONFIG_FILE = PROJECT_DIR / "systems.yaml"  #Config File with system info excluding password, which is asked for at runtime

with open(CONFIG_FILE) as file:
    config = yaml.safe_load(file)  

# --- Part 4: connect to each system, ask who it is, close ---
# Config returns a similar structure to  {"SYSTEMALIAS", {System values separated by key value pairs}}
for system_name, system_info in config["systems"].items():  
    conn = Connection(
        ashost=system_info["ashost"],
        sysnr=system_info["sysnr"],
        client=system_info["client"],
        user=system_info["user"],
        passwd=getpass(f"SAP password for {system_name}: "),
        lang=system_info["lang"],
    )

    info = conn.call("RFC_SYSTEM_INFO")["RFCSI_EXPORT"]
    print(f"System ID ({system_name}):", info["RFCSYSID"])
    print(f"Release ({system_name}):  ", info["RFCSAPRL"])
    print(f"DB host ({system_name}):  ", info["RFCDBHOST"])

    conn.close()  # FIX: inside the loop, so every connection is closed before the next one opens