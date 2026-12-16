---
mode: agent
---
# /rsm-report

Produce the daily RSM report for the SAP system the user names (for example `DEV`).

1. Call `run_all_checks` for that system.
2. Call `get_report_guide` for that system (rules, learned rules, solution phrases,
   examples and the report language).
3. Write the overview rows, following the rules:
   - one row per real finding
   - each row: `severity` ("warning" or "error"), a `problem` text (one fact per line)
     and a matching `solution` phrase in the report language
   - no findings -> pass an empty list of rows
4. Call `save_report` with the rows and tell the user the saved file path.

Learning: if the user corrects the report (e.g. "always ignore X"), propose one short
rule. Only after the user confirms the exact wording, call `add_learned_rule`.

Never invent facts, never hide a CHECK FAILED, never change a check's status.
