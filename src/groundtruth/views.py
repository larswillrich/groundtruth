"""View templates - one definition, every channel.

Nobody knows up front what a given steering committee, CFO or works council
wants to see. So views are *declarative templates* (YAML), not hard-coded
screens: pick sections, order them, filter them. The composer resolves a view
against the central store into a channel-neutral view model; the web cockpit,
PowerPoint, e-mail and Teams channels only render that view model.

    views/steerco.yaml  ->  compose()  ->  web | pptx | email | teams | json
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

import yaml

from .model import (
    RAG,
    Action,
    BudgetLine,
    Decision,
    DecisionProposal,
    Dependency,
    Milestone,
    Program,
    Risk,
    Signal,
    StatusAssessment,
    Workstream,
)
from .store import Store

DEFAULT_TITLES = {
    "headline": "Situation",
    "kpis": "Key figures",
    "decisions": "Decisions needed",
    "status_grid": "Workstream status",
    "watermelons": "Watermelon check: reported vs. computed",
    "signals": "Early warning signals",
    "risks": "Risks",
    "dependencies": "Critical dependencies",
    "milestones": "Milestones",
    "actions": "Open actions",
    "recent_decisions": "Decisions taken",
    "budget": "Budget",
    "audit": "Audit trail",
}


def load_view(views_dir: Path, view_id: str) -> dict:
    spec = yaml.safe_load((views_dir / f"{view_id}.yaml").read_text())
    spec["sections"] = [s if isinstance(s, dict) else {"type": s} for s in spec["sections"]]
    return spec


def list_views(views_dir: Path) -> list[dict]:
    views = [load_view(views_dir, p.stem) for p in views_dir.glob("*.yaml")]
    return sorted(views, key=lambda v: (v.get("order", 99), v["id"]))


class Composer:
    def __init__(self, store: Store):
        s = store
        self.store = s
        self.program = s.all(Program)[0]
        self.ws = {w.id: w for w in s.all(Workstream)}
        self.milestones = {m.id: m for m in s.all(Milestone)}
        self.status = {a.workstream_id: a for a in s.all(StatusAssessment)}
        self.signals = sorted(s.all(Signal), key=lambda x: (-x.severity.rank, x.workstream_id))
        self.proposals = s.all(DecisionProposal)
        self.budget = s.all(BudgetLine)
        self.builders: dict[str, Callable[[dict], object]] = {
            "headline": self.headline, "kpis": self.kpis, "decisions": self.decisions,
            "status_grid": self.status_grid, "watermelons": self.watermelons, "signals": self.signal_list,
            "risks": self.risks, "dependencies": self.dependencies, "milestones": self.milestone_list,
            "actions": self.actions, "recent_decisions": self.recent_decisions, "budget": self.budget_table,
            "audit": self.audit,
        }

    def compose(self, spec: dict) -> dict:
        sections = []
        for sec in spec["sections"]:
            kind = sec["type"]
            if kind not in self.builders:
                raise ValueError(f"Unknown section type '{kind}' in view '{spec['id']}'")
            sections.append({"type": kind, "title": sec.get("title", DEFAULT_TITLES[kind]),
                             "data": self.builders[kind](sec)})
        return {
            "view": {k: spec.get(k, "") for k in ("id", "title", "audience", "description")},
            "program": {"id": self.program.id, "name": self.program.name, "sponsor": self.program.sponsor,
                        "as_of": self.program.as_of.isoformat(), "currency": self.program.currency},
            "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "sections": sections,
        }

    # --- helpers -----------------------------------------------------------

    def _wsname(self, ws_id: str | None) -> str:
        return f"{ws_id} {self.ws[ws_id].name}" if ws_id in self.ws else (ws_id or "Program")

    @staticmethod
    def _refs(sources) -> list[str]:
        seen = []
        for s in sources:
            if s.label() not in seen:
                seen.append(s.label())
        return seen

    def _on_track(self) -> int:
        return sum(a.computed == RAG.GREEN for a in self.status.values())

    # --- section builders --------------------------------------------------

    def headline(self, sec: dict) -> dict:
        n, ok = len(self.status), self._on_track()
        reds = [s for s in self.signals if s.severity == RAG.RED]
        text = f"{ok} of {n} workstreams on track."
        if reds:
            top = reds[0]
            text += f" {self._wsname(top.workstream_id)}: {top.message}"
        if self.proposals:
            n_dec = len(self.proposals)
            text += f" {n_dec} decision{'s' if n_dec > 1 else ''} needed."
        return {"text": text, "refs": self._refs(reds[0].sources) if reds else []}

    def kpis(self, sec: dict) -> list[dict]:
        n = len(self.status)
        reds = sum(s.severity == RAG.RED for s in self.signals)
        confirmed = sum(1 for a in self.status.values() if a.attestation and a.attestation.verdict == "confirmed")
        melons = sum(a.watermelon for a in self.status.values())
        plan = sum(b.planned_to_date for b in self.budget) or 1
        actual = sum(b.actual_to_date for b in self.budget)
        var = (actual - plan) / plan * 100
        return [
            {"label": "Workstreams on track", "value": f"{self._on_track()}/{n}",
             "tone": "green" if self._on_track() == n else "amber"},
            {"label": "Red signals", "value": str(reds), "tone": "red" if reds else "green"},
            {"label": "Decisions needed", "value": str(len(self.proposals)),
             "tone": "amber" if self.proposals else "green"},
            {"label": "Watermelons", "value": str(melons), "tone": "red" if melons else "green",
             "sub": "reported green, computed worse"},
            {"label": "Budget vs. plan", "value": f"{var:+.1f}%", "tone": "amber" if abs(var) > 5 else "green"},
            {"label": "Confirmed by owners", "value": f"{confirmed}/{n}",
             "tone": "green" if confirmed == n else "neutral"},
        ]

    def decisions(self, sec: dict) -> list[dict]:
        return [{"id": p.id, "title": p.title, "context": p.context, "decide_by": p.decide_by.isoformat(),
                 "recommended": p.recommended, "workstream": self._wsname(p.workstream_id),
                 "options": [o.model_dump() for o in p.options], "refs": self._refs(p.sources)}
                for p in self.proposals]

    def status_grid(self, sec: dict) -> list[dict]:
        rows = []
        for ws_id, w in self.ws.items():
            a = self.status.get(ws_id)
            if not a:
                continue
            if sec.get("only_exceptions") and a.computed == RAG.GREEN:
                continue
            rows.append({
                "id": ws_id, "name": w.name, "owner": w.status_owner, "computed": a.computed.value,
                "reported": a.reported.value if a.reported else None, "watermelon": a.watermelon,
                "attestation": a.attestation.model_dump(mode="json") if a.attestation else None,
                "rationale": a.rationale, "refs": self._refs(a.sources)[:4],
            })
        return rows

    def watermelons(self, sec: dict) -> list[dict]:
        return [r for r in self.status_grid({}) if r["watermelon"]]

    def signal_list(self, sec: dict) -> list[dict]:
        floor = RAG(sec.get("min_severity", "amber")).rank
        rows = [{"workstream": self._wsname(s.workstream_id), "severity": s.severity.value, "rule": s.rule,
                 "message": s.message, "refs": self._refs(s.sources)[:3]}
                for s in self.signals if s.severity.rank >= floor]
        return rows[: sec.get("limit", 50)]

    def risks(self, sec: dict) -> list[dict]:
        order = {"high": 0, "medium": 1, "low": 2}
        allowed = set(sec.get("severity", ["high", "medium", "low"]))
        rows = [{"id": r.id, "title": r.title, "severity": r.severity, "workstream": self._wsname(r.workstream_id),
                 "owner": r.owner, "mitigation": r.mitigation, "origin": r.origin, "refs": self._refs(r.sources)}
                for r in sorted(self.store.all(Risk), key=lambda r: order[r.severity]) if r.severity in allowed]
        return rows[: sec.get("limit", 50)]

    def dependencies(self, sec: dict) -> list[dict]:
        risky = {s.milestone_id for s in self.signals if s.milestone_id}
        rows = []
        for d in self.store.all(Dependency):
            m = self.milestones[d.milestone_id]
            rows.append({"id": d.id, "consumer": self._wsname(d.workstream_id),
                         "provider": self._wsname(m.workstream_id), "milestone": f"{m.id} {m.name}",
                         "due": m.due.isoformat(), "at_risk": m.id in risky, "description": d.description})
        if sec.get("only_at_risk"):
            rows = [r for r in rows if r["at_risk"]]
        return rows

    def milestone_list(self, sec: dict) -> list[dict]:
        risky = {s.milestone_id: s.severity.value for s in self.signals if s.milestone_id}
        today = self.program.as_of
        rows = []
        for m in sorted(self.milestones.values(), key=lambda m: m.due):
            state = "done" if m.done else risky.get(m.id, "green")
            rows.append({"id": m.id, "name": m.name, "workstream": self._wsname(m.workstream_id),
                         "due": m.due.isoformat(), "critical": m.critical, "state": state,
                         "days_left": (m.due - today).days})
        if sec.get("only_critical"):
            rows = [r for r in rows if r["critical"]]
        return rows

    def actions(self, sec: dict) -> list[dict]:
        today = self.program.as_of
        rows = [{"title": a.title, "owner": a.owner, "due": a.due.isoformat() if a.due else None,
                 "overdue": bool(a.due and a.due < today), "workstream": self._wsname(a.workstream_id),
                 "refs": self._refs(a.sources)}
                for a in sorted(self.store.all(Action), key=lambda a: a.due or today) if not a.done]
        return rows[: sec.get("limit", 50)]

    def recent_decisions(self, sec: dict) -> list[dict]:
        rows = [{"title": d.title, "date": d.decided_on.isoformat(), "by": d.made_by,
                 "workstream": self._wsname(d.workstream_id), "refs": self._refs(d.sources)}
                for d in sorted(self.store.all(Decision), key=lambda d: d.decided_on, reverse=True)]
        return rows[: sec.get("limit", 20)]

    def budget_table(self, sec: dict) -> list[dict]:
        return [{"workstream": self._wsname(b.workstream_id), "cost_center": b.id, "total": b.total_budget,
                 "plan": b.planned_to_date, "actual": b.actual_to_date, "variance_pct": round(b.variance_pct, 1)}
                for b in sorted(self.budget, key=lambda b: -b.variance_pct)][: sec.get("limit", 50)]

    def audit(self, sec: dict) -> list[dict]:
        return self.store.events(limit=sec.get("limit", 15))
