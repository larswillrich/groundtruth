"""Status Engine - status is computed, not reported.

Derives signals from the ground truth with transparent, configurable rules,
then rolls them up into one status per workstream. Humans do not write the
status any more - they confirm or challenge it, with a reason.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from ..model import (
    RAG,
    Action,
    BudgetLine,
    Milestone,
    Program,
    ReportedStatus,
    Risk,
    Signal,
    StatusAssessment,
    WorkItem,
    Workstream,
)
from ..store import Store

ACTOR = "agent:status-engine"


@dataclass
class Rules:
    """Thresholds are policy, not code - every client tunes them in governance."""

    critical_blocker_red_within_days: int = 30
    blocker_age_amber_days: int = 10
    schedule_gap_amber: float = 0.25
    schedule_gap_red: float = 0.40
    budget_variance_amber_pct: float = 10.0
    budget_variance_red_pct: float = 20.0
    overdue_actions_amber: int = 3


def _sig(ws: str, rule: str, ref: str, severity: RAG, message: str, sources, milestone_id=None) -> Signal:
    return Signal(id=f"SIG-{ws}-{rule}-{ref}", workstream_id=ws, rule=rule, severity=severity,
                  message=message, sources=sources, milestone_id=milestone_id)


class StatusEngine:
    def __init__(self, store: Store, rules: Rules | None = None):
        self.store = store
        self.rules = rules or Rules()

    # --- signals -----------------------------------------------------------

    def signals(self) -> list[Signal]:
        s = self.store
        r = self.rules
        program = s.all(Program)[0]
        today = program.as_of
        milestones = {m.id: m for m in s.all(Milestone)}
        items = s.all(WorkItem)
        out: list[Signal] = []

        # 1+2: blockers
        for it in items:
            if it.status != "blocked" or not it.blocked_since:
                continue
            age = (today - it.blocked_since).days
            m = milestones.get(it.milestone_id or "")
            waiting = f"; waiting on {it.waiting_on}" if it.waiting_on else ""
            if m and m.critical and not m.done:
                days_left = (m.due - today).days
                if days_left <= r.critical_blocker_red_within_days:
                    sev = RAG.RED
                elif age >= r.blocker_age_amber_days:
                    sev = RAG.AMBER
                else:
                    continue  # young blocker, milestone far away: watch, don't alarm
                out.append(_sig(it.workstream_id, "critical-path-blocker", it.key, sev,
                                f"{it.key} blocked for {age} days ({it.blocked_reason}){waiting}. "
                                f"Puts {m.id} '{m.name}' (due {m.due:%d %b}, {days_left} days left) at risk.",
                                it.sources, milestone_id=m.id))
            elif age >= r.blocker_age_amber_days:
                out.append(_sig(it.workstream_id, "aged-blocker", it.key, RAG.AMBER,
                                f"{it.key} blocked for {age} days ({it.blocked_reason}){waiting}.",
                                it.sources, milestone_id=it.milestone_id))

        # 3+4: milestones - overdue and schedule gap
        for m in milestones.values():
            if m.done:
                continue
            if m.due < today:
                out.append(_sig(m.workstream_id, "milestone-overdue", m.id, RAG.RED,
                                f"{m.id} '{m.name}' was due {m.due:%d %b} and is not done.",
                                m.sources, milestone_id=m.id))
                continue
            linked = [i for i in items if i.milestone_id == m.id]
            total = sum(i.points for i in linked)
            if not total:
                continue
            done = sum(i.points for i in linked if i.status == "done") / total
            elapsed = (today - program.start).days / max(1, (m.due - program.start).days)
            gap = elapsed - done
            if gap > r.schedule_gap_amber:
                sev = RAG.RED if gap > r.schedule_gap_red else RAG.AMBER
                out.append(_sig(m.workstream_id, "schedule-gap", m.id, sev,
                                f"{m.id} '{m.name}': {done:.0%} of scope done, {elapsed:.0%} of time elapsed.",
                                [src for i in linked for src in i.sources][:5], milestone_id=m.id))

        # 5: budget
        for b in s.all(BudgetLine):
            v = b.variance_pct
            if v > r.budget_variance_amber_pct:
                sev = RAG.RED if v > r.budget_variance_red_pct else RAG.AMBER
                out.append(_sig(b.workstream_id, "budget-variance", b.id, sev,
                                f"Actuals {v:+.1f}% vs. plan to date (cost center {b.id}).", b.sources))

        # 6: unmitigated high risks
        for risk in s.all(Risk):
            if risk.workstream_id and risk.severity == "high" and not risk.mitigation:
                out.append(_sig(risk.workstream_id, "unmitigated-risk", risk.id, RAG.AMBER,
                                f"High risk without mitigation: \"{risk.title}\"", risk.sources))

        # 7: overdue actions
        by_ws: dict[str, list[Action]] = {}
        for a in s.all(Action):
            if a.workstream_id and not a.done and a.due and a.due < today:
                by_ws.setdefault(a.workstream_id, []).append(a)
        for ws, acts in by_ws.items():
            if len(acts) >= r.overdue_actions_amber:
                out.append(_sig(ws, "overdue-actions", ws, RAG.AMBER,
                                f"{len(acts)} actions overdue.", [x for a in acts for x in a.sources]))
        return out

    # --- roll-up -----------------------------------------------------------

    def assess(self, signals: list[Signal]) -> list[StatusAssessment]:
        reported: dict[str, ReportedStatus] = {}
        for rs in sorted(self.store.all(ReportedStatus), key=lambda x: x.reported_on):
            reported[rs.workstream_id] = rs
        out = []
        for ws in self.store.all(Workstream):
            mine = sorted((x for x in signals if x.workstream_id == ws.id), key=lambda x: -x.severity.rank)
            computed = RAG.worst([x.severity for x in mine])
            previous = self.store.get(StatusAssessment, f"STATUS-{ws.id}")
            keep = previous.attestation if previous and previous.computed == computed else None
            out.append(StatusAssessment(
                id=f"STATUS-{ws.id}", workstream_id=ws.id, computed=computed,
                rationale=[x.message for x in mine] or ["No adverse signals in Jira, SAP CO, RAID log or meetings."],
                signal_ids=[x.id for x in mine],
                reported=reported[ws.id].rag if ws.id in reported else None,
                attestation=keep,
                sources=[src for x in mine for src in x.sources],
            ))
        return out

    def run(self, extra_signals: list[Signal] | None = None) -> list[StatusAssessment]:
        signals = self.signals() + (extra_signals or [])
        self.store.clear(Signal, ACTOR)
        self.store.put_many(signals, ACTOR)
        assessments = self.assess(signals)
        self.store.put_many(assessments, ACTOR)
        return assessments


def today_of(store: Store) -> date:
    return store.all(Program)[0].as_of
