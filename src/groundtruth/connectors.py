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
    BudgetLine,
    Dependency,
    Entity,
    Milestone,
    Program,
    ReportedStatus,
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
    return loaded
