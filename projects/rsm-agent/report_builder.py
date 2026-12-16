# report_builder.py: everything about the report mail, independent of the AI tool.
# - get_report_guide(): the rules, phrases and examples the AI needs to write the rows
# - save_report():      renders the fixed HTML layout with the AI's rows into reports/
from datetime import date
from html import escape
from pathlib import Path
from string import Template

from sap_connection import PROJECT_DIR, load_config

TEMPLATES_DIR = PROJECT_DIR / "templates"
REPORTS_DIR = PROJECT_DIR / "reports"
LEARNED_RULES = TEMPLATES_DIR / "learned_rules.md"
MAX_RULE_LENGTH = 300  # one short rule, not a document

NO_ISSUES = "No new issues to report at the moment."  # used in every language, as in the archive

# Fixed texts per language, taken from the archived mails
TEXTS = {
    "de": {
        "label_date": "Check vom:",
        "label_report": "Bericht:",
        "label_installation": "Installation:",
        "intro": "Im Zuge der Prüfungen des Systems wurden folgende Ergebnisse festgestellt, "
                 "die auf das System eventuell negative Auswirkungen haben.<br>"
                 "Bitte um Kenntnisnahme und Umsetzung der Lösungsvorschläge:",
        "label_overview": "Überblick",
        "sign_off": "Mit freundlichen Grüßen,",
    },
    "en": {
        "label_date": "Check from:",
        "label_report": "Report:",
        "label_installation": "Installation:",
        "intro": "The following issues were found during the daily monitoring, "
                 "which may have negative effects on the system.<br>"
                 "Please take note of the proposed solutions and let us know if there are "
                 "any follow-up questions:",
        "label_overview": "Overview",
        "sign_off": "Best regards,",
    },
}

ICONS = {"warning": "⚠️", "error": "❗"}


def report_settings(system: str) -> dict:
    """The report block of one system from systems.yaml (no access data)."""
    systems = load_config()["systems"]
    if system not in systems:
        raise ValueError(f"Unknown system '{system}'. Known systems: {', '.join(systems)}")
    settings = systems[system].get("report", {})
    return {
        "customer": settings.get("customer", system),
        "installation": settings.get("installation", system),
        "language": settings.get("language", "de"),
        "title": settings.get("title", "Remote System Management Summary"),
        "sign_off": settings.get("sign_off"),  # None = default of the language
    }


def read_template(name: str) -> str:
    return (TEMPLATES_DIR / name).read_text(encoding="utf-8")


def get_report_guide(system: str) -> dict:
    """Everything the AI needs to write the report rows for one system."""
    settings = report_settings(system)
    examples = {path.name: path.read_text(encoding="utf-8")
                for path in sorted((TEMPLATES_DIR / "examples").glob("*.md"))}
    return {
        "system": system,
        "language": settings["language"],
        "customer": settings["customer"],
        "rules": read_template("rsm_rules.md"),
        "learned_rules": LEARNED_RULES.read_text(encoding="utf-8") if LEARNED_RULES.exists() else "",
        "format": read_template("report_format.md"),
        "solution_phrases": read_template("solution_phrases.md"),
        "examples": examples,
    }


def add_learned_rule(rule: str, scope: str = "all") -> str:
    """Append ONE rule line to templates/learned_rules.md. Append only: never edits or deletes."""
    rule = " ".join(rule.split())    # force a single line, no line breaks
    scope = " ".join(scope.split()) or "all"
    if not rule:
        raise ValueError("The rule is empty.")
    if len(rule) > MAX_RULE_LENGTH:
        raise ValueError(f"The rule is longer than {MAX_RULE_LENGTH} characters. Write it shorter.")

    line = f"- {date.today():%Y-%m-%d} [{scope}] {rule}\n"
    with open(LEARNED_RULES, "a", encoding="utf-8") as file:
        file.write(line)
    return f"Added to learned_rules.md: {line.strip()}"


def render_row(row: dict) -> str:
    """One overview row as HTML. Text is escaped, line breaks become <br>."""
    icon = ICONS.get(row.get("severity", "warning"), ICONS["warning"])
    problem = escape(row.get("problem", "")).replace("\n", "<br>")
    solution = escape(row.get("solution", "")).replace("\n", "<br>")
    cell = "border: 1px solid #000; padding: 6px; vertical-align: top;"
    return (f'  <tr><td style="{cell} text-align: center;">{icon}</td>'
            f'<td style="{cell}">{problem}</td><td style="{cell}">{solution}</td></tr>')


def save_report(system: str, rows: list[dict]) -> str:
    """Render the report mail with the given rows and save it as HTML. Returns the file path."""
    settings = report_settings(system)
    texts = TEXTS.get(settings["language"], TEXTS["de"])

    if rows:
        rows_html = "\n".join(render_row(row) for row in rows)
    else:
        cell = "border: 1px solid #000; padding: 6px;"
        rows_html = f'  <tr><td style="{cell}"></td><td style="{cell}" colspan="2">{NO_ISSUES}</td></tr>'

    html = Template(read_template("report_template.html")).substitute(
        title=escape(settings["title"]),
        check_date=date.today().strftime("%d.%m.%Y"),
        customer=escape(settings["customer"]),
        installation=escape(settings["installation"]),
        rows=rows_html,
        sign_off=escape(settings["sign_off"] or texts["sign_off"]),
        label_date=texts["label_date"],
        label_report=texts["label_report"],
        label_installation=texts["label_installation"],
        intro=texts["intro"],
        label_overview=texts["label_overview"],
    )

    REPORTS_DIR.mkdir(exist_ok=True)
    path = REPORTS_DIR / f"{date.today():%Y-%m-%d}_{system}.html"
    path.write_text(html, encoding="utf-8")
    return str(path)
