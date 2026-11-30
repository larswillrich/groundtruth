"""Connectors map source-system data into the Ground Truth Model.

Today these read *exports* (CSV, YAML, transcripts) - the WINGMAN level, which
needs no IT integration at all. AUTOPILOT swaps them for read-only API/MCP
connectors (Jira REST, SAP OData, Graph API for Teams). The output - entities
with source references - stays identical, so nothing downstream changes.
"""

from __future__ import annotations

import csv
from datetime import date
from pathlib import Path

import yaml

from .model import (
    RAG,
    Action,
    BudgetLine,
    Decision,
    Dependency,
    Entity,
    Milestone,
    Program,
    ReportedStatus,
    Risk,
    SourceRef,
    WorkItem,
    Workstream,
)
from .store import Store


def _d(value: str | date | None) -> date | None:
    if not value:
        return None
    return value if isinstance(value, date) else date.fromisoformat(value)


def load_program_plan(path: Path) -> list[Entity]:
    plan = yaml.safe_load(path.read_text())
    src = [SourceRef(system="program-plan", ref=path.name)]
    p = plan["program"]
    out: list[Entity] = [
        Program(
            id=p["id"], name=p["name"], sponsor=p["sponsor"], start=p["start"],
            as_of=p["as_of"], currency=p.get("currency", "EUR"),
            description=p.get("description", "").strip(), sources=src,
        )
    ]
    out += [Workstream(**w, sources=src) for w in plan["workstreams"]]
    out += [Milestone(**m, sources=src) for m in plan["milestones"]]
    out += [Dependency(**d, sources=src) for d in plan.get("dependencies", [])]
    return out


def load_jira_export(path: Path) -> list[WorkItem]:
    items = []
    with path.open() as f:
        for row in csv.DictReader(f):
            items.append(
                WorkItem(
                    id=row["key"], key=row["key"], title=row["summary"],
                    workstream_id=row["workstream"], milestone_id=row["milestone"] or None,
                    status=row["status"], points=int(row["story_points"] or 1),
                    blocked_since=_d(row["blocked_since"]),
                    blocked_reason=row["blocked_reason"] or None,
                    waiting_on=row["waiting_on"] or None,
                    sources=[SourceRef(system="jira", ref=row["key"], excerpt=row["summary"])],
                )
            )
    return items


def load_finance_extract(path: Path) -> list[BudgetLine]:
    lines = []
    with path.open() as f:
        for row in csv.DictReader(f):
            lines.append(
                BudgetLine(
                    id=row["cost_center"], workstream_id=row["workstream"],
                    total_budget=float(row["budget_total"]),
                    planned_to_date=float(row["plan_to_date"]),
                    actual_to_date=float(row["actual_to_date"]),
                    monthly_burn=float(row["monthly_burn"]),
                    sources=[SourceRef(system="sap-co", ref=row["cost_center"])],
                )
            )
    return lines


def load_status_templates(path: Path) -> list[ReportedStatus]:
    out = []
    with path.open() as f:
        for row in csv.DictReader(f):
            out.append(
                ReportedStatus(
                    id=f"{row['workstream']}@{row['reported_on']}",
                    workstream_id=row["workstream"], rag=RAG(row["rag"]),
                    comment=row["comment"], reported_by=row["reported_by"],
                    reported_on=_d(row["reported_on"]),
                    sources=[SourceRef(system="status-template", ref=f"{path.name}:{row['workstream']}")],
                )
            )
    return out


def _src(item: dict, fallback: str) -> list[SourceRef]:
    s = item.get("source")
    if isinstance(s, dict):
        return [SourceRef(**s)]
    if s:
        return [SourceRef(system="raid", ref=str(s))]
    return [SourceRef(system="unsourced", ref=fallback)]


def load_raid(path: Path) -> list[Entity]:
    """RAID items extracted by a person or by the host coding agent (Claude Code, Codex).

    This is how GROUNDTRUTH uses the LLM the user already has: the agent reads
    the transcripts, writes raid.yaml with a source for every item, and the
    deterministic engine takes it from there.
    """
    data = yaml.safe_load(path.read_text()) or {}
    out: list[Entity] = []
    for i, d in enumerate(data.get("decisions") or [], start=1):
        out.append(Decision(id=d.get("id") or f"DEC-{i:03d}", title=d["title"], decided_on=d["date"],
                            made_by=d.get("made_by"), workstream_id=d.get("workstream"),
                            sources=_src(d, f"{path.name}#decisions[{i}]")))
    for i, a in enumerate(data.get("actions") or [], start=1):
        out.append(Action(id=a.get("id") or f"ACT-{i:03d}", title=a["title"], owner=a.get("owner"),
                          due=_d(a.get("due")), done=bool(a.get("done", False)), workstream_id=a.get("workstream"),
                          sources=_src(a, f"{path.name}#actions[{i}]")))
    for i, r in enumerate(data.get("risks") or [], start=1):
        out.append(Risk(id=r.get("id") or f"RSK-{i:03d}", title=r["title"], severity=r.get("severity", "medium"),
                        mitigation=r.get("mitigation"), owner=r.get("owner"), workstream_id=r.get("workstream"),
                        origin=r.get("origin", "meeting"), sources=_src(r, f"{path.name}#risks[{i}]")))
    return out


FILES = {
    "program.yaml": load_program_plan,
    "jira_export.csv": load_jira_export,
    "finance_extract.csv": load_finance_extract,
    "status_templates.csv": load_status_templates,
    "raid.yaml": load_raid,
}


def validate_folder(folder: Path) -> tuple[list[str], list[str]]:
    """Check a programme folder against the import format. Returns (ok, problems)."""
    ok: list[str] = []
    problems: list[str] = []
    loaded: dict[str, list] = {}
    if not (folder / "program.yaml").exists():
        return ok, [f"{folder}/program.yaml is missing (required)"]
    for name, loader in FILES.items():
        path = folder / name
        if not path.exists():
            continue
        try:
            loaded[name] = loader(path)
            ok.append(f"{name}: {len(loaded[name])} records")
        except Exception as exc:  # report every problem, not just the first
            first = str(exc).strip().splitlines()
            problems.append(f"{name}: {' '.join(first[:3])}")
    plan = loaded.get("program.yaml", [])
    ws = {e.id for e in plan if isinstance(e, Workstream)}
    ms = {e.id for e in plan if isinstance(e, Milestone)}
    if plan and not any(isinstance(e, Program) for e in plan):
        problems.append("program.yaml: 'program' block missing")

    def check(name: str, label: str, value: str | None, allowed: set[str]) -> None:
        if value and value not in allowed:
            problems.append(f"{name}: {label} '{value}' is not defined in program.yaml")

    for e in plan:
        if isinstance(e, Milestone):
            check("program.yaml", f"milestone {e.id} workstream", e.workstream_id, ws)
        if isinstance(e, Dependency):
            check("program.yaml", f"dependency {e.id} workstream", e.workstream_id, ws)
            check("program.yaml", f"dependency {e.id} milestone", e.milestone_id, ms)
    for e in loaded.get("jira_export.csv", []):
        check("jira_export.csv", f"{e.key} workstream", e.workstream_id, ws)
        check("jira_export.csv", f"{e.key} milestone", e.milestone_id, ms)
        if e.status == "blocked" and not e.blocked_since:
            problems.append(f"jira_export.csv: {e.key} is blocked but has no blocked_since date")
    for name in ("finance_extract.csv", "status_templates.csv", "raid.yaml"):
        for e in loaded.get(name, []):
            check(name, f"{e.id} workstream", getattr(e, "workstream_id", None), ws)
    for e in loaded.get("raid.yaml", []):
        if e.sources[0].system == "unsourced":
            problems.append(f"raid.yaml: {e.id} '{e.title[:40]}' has no source - every item needs one")
    return ok, problems


def ingest_folder(store: Store, folder: Path, actor: str = "connector:files") -> dict[str, int]:
    """Load a program folder (see demo/phoenix) into the central store."""
    loaded: dict[str, int] = {}

    def put(entities: list[Entity], name: str) -> None:
        store.put_many(entities, actor)
        loaded[name] = len(entities)

    put(load_program_plan(folder / "program.yaml"), "program-plan")
    if (folder / "jira_export.csv").exists():
        put(load_jira_export(folder / "jira_export.csv"), "jira")
    if (folder / "finance_extract.csv").exists():
        put(load_finance_extract(folder / "finance_extract.csv"), "sap-co")
    if (folder / "status_templates.csv").exists():
        put(load_status_templates(folder / "status_templates.csv"), "status-templates")
    if (folder / "raid.yaml").exists():
        put(load_raid(folder / "raid.yaml"), "raid")
    return loaded
