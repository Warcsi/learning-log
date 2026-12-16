# mcp_server.py: makes the RSM checks and the report available as tools for an AI agent (MCP).
# Started by the AI tool in the background. NEVER use print() here:
# stdout is the channel the server and the AI tool talk through.
from mcp.server.mcpserver import MCPServer

import report_builder
from checks.registry import CHECKS, MANUAL_CHECKS
from sap_connection import connect, load_config

mcp = MCPServer("rsm-agent")


def get_system(system: str) -> dict:
    """Look up one system in systems.yaml, with a clear error for unknown names."""
    systems = load_config()["systems"]
    if system not in systems:
        raise ValueError(f"Unknown system '{system}'. Known systems: {', '.join(systems)}")
    return systems[system]


def run_one(check_function, conn) -> dict:
    """Run one check and turn the result into a clear status, never an exception."""
    try:
        findings = check_function(conn)
    except Exception as error:
        return {"status": "CHECK FAILED", "error": str(error)}
    if not findings:
        return {"status": "OK"}
    return {"status": "FINDINGS", "findings": findings}


def list_systems() -> list[str]:
    """List the SAP systems configured for RSM monitoring (names only, no access data)."""
    return list(load_config()["systems"])


def list_checks() -> dict:
    """List the automated RSM checks (SAP transaction names, in routine order)
    and the checks that must still be done manually."""
    return {"automated": list(CHECKS), "manual": MANUAL_CHECKS}


def run_check(system: str, check: str) -> dict:
    """Run ONE RSM check (e.g. 'SM37') on one SAP system (e.g. 'DEV').
    Use this to re-check or drill into a single transaction.
    Returns status OK, FINDINGS (with a list of findings) or CHECK FAILED (with the error)."""
    if check not in CHECKS:
        raise ValueError(f"Unknown check '{check}'. Available: {', '.join(CHECKS)}")
    conn = connect(system, get_system(system))
    try:
        return run_one(CHECKS[check], conn)
    finally:
        conn.close()


def run_all_checks(system: str) -> dict:
    """Run the complete daily RSM routine on one SAP system (e.g. 'DEV').
    Returns one result per check (status OK, FINDINGS or CHECK FAILED)
    plus the list of checks that must still be done manually."""
    conn = connect(system, get_system(system))
    try:
        results = {name: run_one(function, conn) for name, function in CHECKS.items()}
    finally:
        conn.close()
    return {"system": system, "checks": results, "manual_checks": MANUAL_CHECKS}


def get_report_guide(system: str) -> dict:
    """Get the rules, standard solution phrases, examples and language for the RSM report
    of one system. Call this AFTER run_all_checks and BEFORE save_report."""
    return report_builder.get_report_guide(system)


def save_report(system: str, rows: list[dict]) -> str:
    """Save the RSM report mail for one system in the fixed company layout.
    rows: list of {"severity": "warning"|"error", "problem": "...", "solution": "..."}
    following the rules from get_report_guide. An empty list means no new issues.
    Returns the path of the HTML file; the user opens it, copies it into Outlook and sends it."""
    return report_builder.save_report(system, rows)


def add_learned_rule(rule: str, scope: str = "all") -> str:
    """Save ONE new report rule (e.g. 'Ignore SM21 A23 debugger messages') so future reports follow it.
    ONLY call this after the user has explicitly confirmed the exact rule text.
    scope: 'all', a customer name (e.g. 'CustomerA') or a system (e.g. 'DEV').
    The rule is appended to templates/learned_rules.md; nothing is edited or deleted."""
    return report_builder.add_learned_rule(rule, scope)


# Register the functions as tools. They stay plain Python functions for direct testing.
for tool in (list_systems, list_checks, run_check, run_all_checks,
             get_report_guide, save_report, add_learned_rule):
    mcp.tool()(tool)


if __name__ == "__main__":
    mcp.run(transport="stdio")
