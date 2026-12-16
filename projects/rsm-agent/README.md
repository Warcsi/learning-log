# RSM Agent

> **Portfolio version.** This is a sanitized, public copy of an internal tool.
> All customer and company data has been removed; system names, hosts and users are
> placeholders (`DEV`, `dev.example.local`, `RFC_READER`). It runs against your own
> `systems.yaml`, which is git-ignored. See **What is not in git**.


## Goal

An AI agent that automatically carries out the internally defined RSM (Remote Service Monitoring)
activities on SAP on-premise systems, covering these transactions:

SM50, SM13, SM21, SM37, STMS_IMPORT, SM12, SM04, SP01, SM35, ST22, ST03N, ST02, ST06, SM58, SMQ2, SMQ1 and DBACOCKPIT

Done manually, these checks take up to 30 minutes per system and have to be done daily.

The project:

- reads the SAP data with Python over RFC (read-only)
- uses an LLM to judge the findings and write the RSM report mail in the company format
- reads system access data from one central config file, passwords from Windows Credential Manager

## Prerequisites

- Windows laptop with VPN access to the SAP systems
- Python 3.11 (installed through uv)
- uv
- SAP NW RFC SDK 7.50 for **Windows on x64 64-bit**
- An S-user with download rights on the SAP Support Portal
- An RFC user per SAP system with read authorizations (S_RFC, S_TABU_DIS / S_TABU_NAM, S_XMI_PROD)
- VS Code with GitHub Copilot (agent mode, MCP allowed by the organization), or another
  MCP-compatible AI tool such as Claude Desktop or Claude Code
- The internal `templates` folder (not in git, see "Installation for a new user")

## Installation for a new user

About one hour, once per laptop.

1. **Install uv** and open a **new** PowerShell window afterwards:

   ```powershell
   powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
   ```

2. **Get the project** into a local folder **outside OneDrive**, e.g. `C:\Users\<you>\projects\rsm_agent`:

   ```powershell
   git clone <repository-url> C:\Users\<you>\projects\rsm_agent
   cd C:\Users\<you>\projects\rsm_agent
   uv sync
   ```

   `uv sync` installs Python 3.11 and all packages from `uv.lock`.

3. **Add the SAP NW RFC SDK:** download it for Windows on x64 64-bit and unpack it so that
   `nwrfcsdk\lib\sapnwrfc.dll` exists in the project folder.

4. **Add the templates:** copy the internal `templates` folder (rules, solution phrases, mail layout,
   example mails) into the project folder. Ask the project owner where it is stored.

5. **Configure the systems:** copy `systems.example.yaml` to `systems.yaml` and fill in your systems
   (host, instance number, client, RFC user, report settings).

6. **Store the passwords** once per system (see "Storing passwords"):

   ```powershell
   uv run keyring set rsm-agent/<SYSTEM> <USER>
   ```

7. **Test the connection:**

   ```powershell
   uv run ping.py
   ```

   It prints system ID, release and DB host of every system, without asking for a password.

8. **Open the project in VS Code.** `.vscode\mcp.json` registers the MCP server `rsm-agent`
   automatically. Start it once in the MCP server list and allow it.

## Daily use

1. Open the project folder in VS Code.
2. In Copilot chat (agent mode), type `/rsm-report` and enter the system, e.g. `DEV`.
3. Copilot runs the checks and saves the report as `reports\<date>_<SYSTEM>.html`.
4. Open the HTML file, select all, copy, and paste it into the Outlook mail.
   For CustomerA: forward the Daily Monitoring mail and paste the report above it.
5. Correct the report in the chat if needed ("ignore that", "always mention X").
   Copilot proposes a rule and saves it in `templates\learned_rules.md` after you confirm.

Without AI, for a quick look in the terminal:

```powershell
uv run run_checks.py    # all checks on all systems, results printed
```

## Storing passwords

Passwords are never written to a file. Each user stores them once in
**Windows Credential Manager** (encrypted by Windows, readable only by their own
Windows user).

**Add a password** (once per system):

    uv run keyring set rsm-agent/<SYSTEM> <USER>

- `<SYSTEM>` is the system name from `systems.yaml`, e.g. `DEV`
- `<USER>` is the `user` of that system in `systems.yaml`, e.g. `RFC_READER`

The command asks for the password; nothing is shown while typing.

Example:

    uv run keyring set rsm-agent/DEV RFC_READER

**Change a password:** run the same command again; it overwrites the old one.

**Remove a password:**

    uv run keyring del rsm-agent/DEV RFC_READER

**Check what is stored:** Start menu → *Credential Manager* → *Windows Credentials* →
entries starting with `rsm-agent/`.

**New system:** add it to `systems.yaml`, then store its password with the command above.

## What is not in git

| Path | Why |
| --- | --- |
| `nwrfcsdk/` | Licence-gated, every user downloads their own copy |
| `systems.yaml` | Host names, clients and users of customer systems |
| `templates/` | Internal rules and customer mail examples, distributed internally |
| `reports/` | Generated mails contain customer system data |
| `.venv/`, `__pycache__/` | Rebuilt automatically (`uv sync`) |
| `*.log` (e.g. `dev_rfc.log`) | RFC SDK trace files, can contain connection details |

Note: because `templates/` is not in git, rules learned on one laptop (`templates/learned_rules.md`)
must be shared manually, e.g. by copying the file back to the internal templates folder.

## Development steps

1. **Install uv**

   ```powershell
   powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
   ```

   Then open a **new** PowerShell window, so it picks up the updated PATH.

2. **Install Python 3.11**

   ```powershell
   uv python install 3.11
   ```

3. **Create the project folder outside OneDrive**, for example `C:\Users\<you>\projects\rsm-agent`.
   OneDrive would sync thousands of files in `.venv`, lock files while it syncs, and upload the SDK.

4. **Download the SAP NW RFC SDK** for Windows on x64 64-bit and unpack it into `rsm-agent\nwrfcsdk`.
   Check that `nwrfcsdk\lib` contains `.dll` files such as `sapnwrfc.dll`.

5. **Initialise the project.** In PowerShell, change to the project folder and run:

   | Command | What it does |
   | --- | --- |
   | `uv --version` | Checks that uv is installed |
   | `uv init --python 3.11` | Turns the folder into a project fixed to Python 3.11, which pyrfc needs because it is archived, adds .python-version and pyproject.toml |
   | `uv add "pyrfc==3.3.1"` | Creates the virtual environment `.venv` and installs pyrfc into it, version has to explicitly given or it fails |

6. **Keep the SDK out of git.** Add `nwrfcsdk/` to `.gitignore`.
   The SDK is licence-gated and may not be redistributed. Every user downloads their own copy.

7. **Added ping.py**, a short test program to check that the SDK is available and working.
   Used for fixing the initial dependency and connection bugs. On execution it prints some system
   info to the console. The uploaded version contains no data of a real system.
   At first the password was requested with `getpass()`; since step 21 it comes from
   Windows Credential Manager.

8. **Install pyyaml** with uv:

   ```powershell
   uv add pyyaml
   ```

9. **Added systems.yaml** and added it to `.gitignore`.
   A template file (`systems.example.yaml`) is included; create your own `systems.yaml` from it.

10. **Changed ping.py to read the systems from systems.yaml.**

11. **Added the `checks` folder with `__init__.py` and the first transaction file (SM50).**
    Since Python 3.3 a folder without `__init__.py` can still be imported (namespace package),
    but the empty file makes `checks` an explicit, regular package, which is the clearer choice.

12. **Added sap_connection.py:** sets up the SDK, reads the config and connects to a system.

13. **Added run_checks.py, the orchestrator:** runs every check on every system.

14. **Added `read_table()` to sap_connection.py:** one shared way to read SAP tables with
    `RFC_READ_TABLE`, used by every table-based check.

15. **Added checks/helpers.py:** shared date helpers (last business day, SAP date formats).

16. **Made run_checks.py crash-proof:** each check runs inside `try` / `except`. A failing check
    prints `CHECK FAILED` and the other checks still run.

17. **Added the remaining checks** in the order of the RSM rules: SM13, SM21, SM37, STMS_IMPORT,
    SM12, SM04, SP01, SM35, ST22, ST03N, ST02, ST06, SM58, SMQ2, SMQ1.

18. **Added discover.py**, a developer tool that prints a function module's parameters or a table's
    columns, straight from SAP:

    ```powershell
    uv run discover.py TH_USER_LIST
    uv run discover.py --table APQI
    ```

19. **Added explore_sm21.py and explore_dbacockpit.py** to look at raw data before writing checks.
    Both were removed afterwards: SM21 is now a check, DBACOCKPIT stays manual.

20. **Evaluated DBACOCKPIT:** stays a manual check (see Check coverage).

21. **Passwords moved to Windows Credential Manager.** Installed `keyring`:

    ```powershell
    uv add keyring
    ```

    `connect()` in `sap_connection.py` now reads each system's password from
    Windows Credential Manager instead of asking with `getpass`. This is needed for
    the MCP server, which runs in the background without a terminal to type into.
    If no password is stored, `connect()` stops with an error that names the
    command to run.

22. **Moved the check list to `checks/registry.py`.** `run_checks.py` and the MCP server both import
    `CHECKS` from there, so a new check appears in both. `MANUAL_CHECKS` lists DBACOCKPIT.

23. **Added the MCP server `mcp_server.py`.** Installed the MCP package (version 2.x, class `MCPServer`):

    ```powershell
    uv add "mcp[cli]"
    ```

    The server offers the checks as tools to an AI agent over stdio. No `print()` in the server:
    stdout is the channel to the AI tool.

24. **Connected the server to GitHub Copilot in VS Code** with `.vscode/mcp.json`.
    First successful AI-written report on the test system DEV.

25. **Analysed the RSM mail archive** (several customers, multiple systems) and built the report from it:
    `report_builder.py` renders the fixed company mail layout, the AI only writes the table rows.
    Rules, solution phrases and redacted examples are in `templates/`.
    ST22 findings now include program, time range and count, as in the archived mails.

26. **Added the `/rsm-report` command** (`.github/prompts/rsm-report.prompt.md`) for Copilot chat.

27. **Added learning:** the tool `add_learned_rule` appends a confirmed rule to
    `templates/learned_rules.md`. It can only add lines, never edit or delete.

## How a run works

### In the terminal (run_checks.py)

```mermaid
flowchart TD
    A[run_checks.py] --> B[load_config: read systems.yaml]
    B --> C{Next system?}
    C -- yes --> D[connect: password from Credential Manager, log on via RFC]
    D --> E{Next check in CHECKS?}
    E -- yes --> F[check_xxx with the open connection]
    F -- findings --> G[print OK or the findings]
    F -- error --> H[print CHECK FAILED]
    G --> E
    H --> E
    E -- no --> I[conn.close]
    I --> C
    C -- no --> J[done]
```

### With the AI (/rsm-report)

```mermaid
flowchart TD
    A[User: /rsm-report DEV] --> B[AI calls run_all_checks]
    B --> C[AI calls get_report_guide: rules, phrases, examples, language]
    C --> D[AI writes the table rows]
    D --> E[AI calls save_report]
    E --> F[reports/date_PH3.html in the fixed layout]
    F --> G[User copies it into Outlook and sends it]
    G --> H{Correction needed?}
    H -- yes --> I[AI proposes a rule, user confirms, add_learned_rule]
    H -- no --> J[done]
```

## Project structure

### Core files

| File | Function | What it does | Settings |
| --- | --- | --- | --- |
| `sap_connection.py` | *(runs on import)* | Points Python, pyrfc and Windows to the SDK DLLs in `nwrfcsdk\lib` | `PROJECT_DIR`, `SDK_LIB`, `CONFIG_FILE` |
| | `load_config()` | Reads `systems.yaml` and returns it as a dictionary | — |
| | `connect(system_name, system_info)` | Gets the password from Windows Credential Manager and returns an open RFC connection | Credential name `rsm-agent/<SYSTEM>` |
| | `read_table(conn, table, fields, where, max_rows)` | Reads an SAP table with `RFC_READ_TABLE` and returns a list of dictionaries | `max_rows` default 500; fields max. 512 characters per row, WHERE max. 72 characters |
| `run_checks.py` | *(script)* | Runs every check in `CHECKS` on every system and prints the results | — |
| `checks/registry.py` | — | The list of all checks, used by `run_checks.py` and `mcp_server.py` | `CHECKS`, `MANUAL_CHECKS` |
| `checks/helpers.py` | `last_business_day(today)` | The last working day before today (Monday → Friday) | Holidays not yet handled |
| | `sap_date(day)` | Date → SAP format `YYYYMMDD` | — |
| | `sap_datetime(date_text, time_text)` | SAP date + time → Python datetime, `None` if the format is unexpected | — |
| `mcp_server.py` | `list_systems()` | Tool: system names from `systems.yaml` (no access data) | — |
| | `list_checks()` | Tool: automated and manual checks | — |
| | `run_check(system, check)` | Tool: runs one check | — |
| | `run_all_checks(system)` | Tool: runs the whole routine on one system | — |
| | `get_report_guide(system)` | Tool: rules, learned rules, solution phrases, examples, language | — |
| | `save_report(system, rows)` | Tool: saves the report mail as HTML in `reports/` | — |
| | `add_learned_rule(rule, scope)` | Tool: appends one confirmed rule to `templates/learned_rules.md` | — |
| `report_builder.py` | `get_report_guide()`, `save_report()`, `add_learned_rule()` | The report logic behind the three report tools | `TEXTS` (fixed texts per language), `MAX_RULE_LENGTH = 300` |
| `ping.py` | *(script)* | Connection test: prints system ID, release and DB host | — |
| `discover.py` | `show_function()`, `show_table()` | Prints a function module's parameters or a table's columns | — |
| `systems.yaml` | — | One entry per system: host, instance, client, user, language, report settings. No passwords | Not in git |
| `.vscode/mcp.json` | — | Registers the MCP server for GitHub Copilot in VS Code | — |
| `.github/prompts/rsm-report.prompt.md` | — | The `/rsm-report` command, including the learning instructions | — |

### Templates (internal, not in git)

| File | Content | Used by |
| --- | --- | --- |
| `templates/rsm_rules.md` | What becomes a report row, what is ignored | AI |
| `templates/learned_rules.md` | Rules added by the agent after confirmation | AI |
| `templates/solution_phrases.md` | Standard solution texts (German and English) | AI |
| `templates/report_format.md` | How a row is filled | AI |
| `templates/report_template.html` | The fixed mail layout | `report_builder.py` |
| `templates/examples/` | Redacted example mails | AI |

### Checks

Every check is one function `check_xxx(conn)` that returns a list of findings. An empty list means OK.

| Check | File | Function | Source in SAP | Rule | Settings |
| --- | --- | --- | --- | --- | --- |
| SM50 | `checks/sm50.py` | `check_sm50` | `TH_SERVER_LIST`, `TH_WPINFO` | DIA, BTC, UPD, SPO processes running longer than allowed | `CHECKED_TYPES = {1, 2, 4, 5}`, `MAX_SECONDS = 1000` |
| SM13 | `checks/sm13.py` | `check_sm13`, `parse_vbdate` | Table `VBHDR` | Failed updates (return code ≠ 0) or updates stuck for over an hour | `MAX_AGE_MINUTES = 60` |
| SM21 | `checks/sm21.py` | `check_sm21`, `read_syslog_lines`, `parse_syslog` | `BAPI_XMI_LOGON`, `SXMI_XMB_SYSLOG_READ` | Syslog since the last business day, grouped by message type | `MAX_GROUPS = 15`, `IGNORED_MESSAGE_IDS = {E0A, BBD, R47, R48}` |
| SM37 | `checks/sm37.py` | `check_sm37` | Table `TBTCO` | Canceled jobs since the last business day | — |
| STMS_IMPORT | `checks/stms.py` | `check_stms` | Table `TPALOG` | Imports since the last business day with return code ≥ 8 | `MIN_ERROR_CODE = 8`, `MAX_ROWS = 5000` |
| SM12 | `checks/sm12.py` | `check_sm12` | `ENQUEUE_READ` | Locks older than a day | `MAX_AGE_HOURS = 24` |
| SM04 | `checks/sm04.py` | `check_sm04` | `TH_USER_LIST`, table `USR02` | GUI sessions open longer than 24 hours (via last logon) | `MAX_SESSION_HOURS = 24` |
| SP01 | `checks/sp01.py` | `check_sp01` | Table `TSP02` | Output requests with problems or errors since the last business day | — |
| SM35 | `checks/sm35.py` | `check_sm35` | Table `APQI` | Batch input sessions with errors since the last business day | — |
| ST22 | `checks/st22.py` | `check_st22`, `parse_flist`, `mail_time` | View `SNAP_BEG` | Dumps since the last business day, grouped by error type, with program, time range and count | — |
| ST03N | `checks/st03n.py` | `check_st03n` | `SWNC_COLLECTOR_GET_AGGREGATES` | Average dialog response time of the last business day | `MAX_AVG_MS = 1000` |
| ST02 | `checks/st02.py` | `check_st02` | `SAPTUNE_GET_SUMMARY_STATISTIC` | Buffers with too many swaps since startup | `MAX_SWAPS = 100_000` |
| ST06 | `checks/st06.py` | `check_st06` | `FILL_SNAPSHOT_DATA` (LOCAL) | CPU idle, paging, free memory | `MIN_IDLE_PERCENT = 20`, `MIN_FREE_MEM_PERCENT = 5` |
| SM58 | `checks/sm58.py` | `check_sm58` | Table `ARFCSSTATE` | Failed tRFC calls since the last business day, older than 30 min | `MAX_AGE_MINUTES = 30`, `MAX_ROWS = 5000` |
| SMQ2 | `checks/qrfc.py` | `check_smq2` | Table `TRFCQIN` | Every inbound queue entry older than 30 min | `MAX_AGE_MINUTES = 30`, `MAX_ROWS = 5000` |
| SMQ1 | `checks/qrfc.py` | `check_smq1` | Table `TRFCQOUT` | Outbound queues in an error state only | `ERROR_STATES` |
| (shared) | `checks/qrfc.py` | `check_queue_table` | — | Shared logic for SMQ1 and SMQ2 | `only_errors` |

## Check coverage

| Status | Checks |
| --- | --- |
| ✅ Automated | SM50, SM13, SM21, SM37, STMS_IMPORT, SM12, SM04, SP01, SM35, ST22, ST03N, ST02, ST06, SM58, SMQ2, SMQ1 |
| ✋ Manual | DBACOCKPIT: no remote-enabled data source; automation would need a HANA monitoring user |

### Known limitations

- **ST06** reads only the application server you are connected to (REMOTE mode fails on this release).
- **SM04, SMQ1, SMQ2** only see the logon client (client-dependent tables).
- **SM04** only sees the application server you are connected to.
- **SM37** does not read the job log yet, so the report has no error message for canceled jobs.
- **SP01** is correct by design but not yet tested against a real spool error.
- **Times** are compared with the laptop's clock, not the SAP server's.
- **Holidays** are not yet handled in "last business day".

### Decisions

- **Old errors** (SM13, SM35): only new issues are reported, as in the mail archive. ✅ decided
- **Open:** SM12 system lock `FDC_TIMERDAEMON_LOCK`: ignore?
- **Open:** SM21 ABAP debugger (A23): report on all systems, or only on production?
- **Open:** which AI tools the organization approves for customer system data.

## Errors (step, error message, fix)

### Step 4: `nwrfcsdk\lib` has no `sapnwrfc.dll`

- **Error:** the lib folder only contains `.so` files, such as `libsapnwrfc.so`.
- **Cause:** the Linux package was downloaded. The software center's operating-system filter often
  defaults to Linux.
- **Fix:** download the package labelled **Windows on x64 64-bit** and unpack it again.

### Step 5: `uv --version` is not recognised

- **Error:** `uv : Die Benennung "uv" wurde nicht als Name eines Cmdlet ... erkannt`
- **Cause:** uv installs to `C:\Users\<you>\.local\bin` no matter which folder you run the installer
  from. A PowerShell window that was open during the install doesn't know that folder yet. On a
  managed laptop, the installer may also not be allowed to update the PATH permanently.
- **Fix:**
  1. Open a new PowerShell window and run `uv --version` again.

### Step 5: `uv add pyrfc` fails with "all versions of pyrfc were yanked"

- **Error:** `No solution found when resolving dependencies ... Because all versions of pyrfc were yanked (reason: No longer supported ...)`
- **Cause:** SAP archived PyRFC and yanked all 19 releases on PyPI on Aug 20, 2024. Installers skip
  yanked releases unless one exact version is requested.
- **Fix:** pin the exact version:

  ```powershell
  uv add "pyrfc==3.3.1"
  ```

### Step 7: `ModuleNotFoundError: No module named 'pyrfc'`

- **Error:** `ModuleNotFoundError: No module named 'pyrfc'`
- **Cause:** the script was started with `py ping.py`. `py` uses the Python installed on Windows,
  not the project's Python in `.venv`, and pyrfc is only installed in `.venv`.
- **Fix:** always start scripts with uv:

  ```powershell
  uv run ping.py
  ```

### Step 7: `FileNotFoundError: [WinError 3]` on `os.add_dll_directory`

- **Error:** `FileNotFoundError: [WinError 3] Das System kann den angegebenen Pfad nicht finden: '...\rsm_agent\ping.py\nwrfcsdk\lib'`
- **Cause:** the SDK path was built from the script file itself, not from its folder. The path
  went "into" `ping.py` as if it were a folder.
- **Fix:** add `.parent` to go from the file to the folder it is in:

  ```python
  SDK_LIB = Path(__file__).resolve().parent / "nwrfcsdk" / "lib"
  ```

### Step 7: `TypeError: 'WindowsPath' object is not callable`

- **Error:** `TypeError: 'WindowsPath' object is not callable`
- **Cause:** `.parent()` was written with brackets. `.parent` is an attribute (a value the object
  already holds), not a method (an action), so it can't be called with `()`.
- **Fix:** write `.parent` without brackets. Methods such as `.resolve()` take brackets; attributes
  such as `.parent` don't.

### Step 7: `Could not open the ICU common library`

- **Error:** `Could not open the ICU common library. The following files must be in the path described by the environment variable "PATH": icuuc57.dll, icudt57.dll, icuin57.dll`
- **Cause:** the DLLs are loaded twice, by two different programs. Python loads `sapnwrfc.dll` at
  `import pyrfc` and finds it through `os.add_dll_directory`. When the connection opens,
  `sapnwrfc.dll` loads its own ICU DLLs, and it only searches the folders on PATH. The error
  appears after the password prompt, which shows that the import itself worked.
- **Fix:** add the SDK's lib folder to PATH inside the script, before importing pyrfc. This only
  lasts while the script runs and changes nothing on the PC:

  ```python
  os.environ["PATH"] = str(SDK_LIB) + os.pathsep + os.environ["PATH"]
  ```

## AI-assisted development

AI was used to help with documentation, planning, PowerShell errors, finding compatible Python versions,
the MCP server and the analysis of the mail archive.

## Sources

- [PyRFC (archived), SAP on GitHub](https://github.com/SAP-archive/PyRFC)
- [SAP NW RFC SDK download, SAP for Me](https://me.sap.com/swdcnav/products/_APP=00200682500000001943&_EVENT=DISPHIER&HEADER=Y&FUNCTIONBAR=N&EVENT=TREE&NE=NAVIGATE&ENR=01200314690100002214&V=MAINT)
- [uv documentation](https://docs.astral.sh/uv/)
- [MCP Python SDK v2 migration guide](https://py.sdk.modelcontextprotocol.io/v2/migration/)
- [VS Code: prompt files](https://code.visualstudio.com/docs/agent-customization/prompt-files)
