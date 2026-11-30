"""Early Warning Agent - follows risk along dependencies and prepares decisions.

Two jobs:
1. Propagation: if a milestone is at risk, every workstream depending on it
   gets a signal - before anyone in that workstream has noticed.
2. Decision preparation: for every red critical-path blocker it drafts a
   decision proposal with options and quantified impact, ready for the
   steering committee. Humans decide; the agent does the homework.
"""

from __future__ import annotations

from datetime import timedelta

from ..model import (
    RAG,
    BudgetLine,
    DecisionProposal,
    Dependency,
    Milestone,
    Option,
    Program,
    Signal,
    WorkItem,
    Workstream,
)
from ..store import Store

ACTOR = "agent:early-warning"
SLIP_WEEKS = 3


class EarlyWarningAgent:
    def __init__(self, store: Store):
        self.store = store

    def propagate(self, signals: list[Signal]) -> list[Signal]:
        at_risk = {s.milestone_id: s for s in signals if s.milestone_id and s.severity != RAG.GREEN}
        milestones = {m.id: m for m in self.store.all(Milestone)}
        out = []
        for d in self.store.all(Dependency):
            cause = at_risk.get(d.milestone_id)
            if not cause or cause.workstream_id == d.workstream_id:
                continue
            m = milestones[d.milestone_id]
            out.append(Signal(
                id=f"SIG-{d.workstream_id}-upstream-risk-{d.id}", workstream_id=d.workstream_id,
                rule="upstream-risk", severity=RAG.AMBER, milestone_id=None,
                message=f"Depends on {m.id} '{m.name}' ({m.workstream_id}), which is at risk "
                        f"via {d.id}: {d.description}.",
                sources=d.sources + cause.sources,
            ))
        return out

    def propose(self, signals: list[Signal]) -> list[DecisionProposal]:
        s = self.store
        today = s.all(Program)[0].as_of
        currency = s.all(Program)[0].currency
        items = {i.key: i for i in s.all(WorkItem)}
        milestones = {m.id: m for m in s.all(Milestone)}
        names = {w.id: w.name for w in s.all(Workstream)}
        burn = {b.workstream_id: b.monthly_burn for b in s.all(BudgetLine)}
        deps = s.all(Dependency)
        out = []
        for sig in signals:
            if sig.rule != "critical-path-blocker" or sig.severity != RAG.RED:
                continue
            item = items[sig.id.rsplit("-critical-path-blocker-", 1)[1]]
            m = milestones[sig.milestone_id]
            dependents = [d.workstream_id for d in deps if d.milestone_id == m.id]
            affected = [m.workstream_id, *dependents]
            delay_cost = round(sum(burn.get(w, 0) for w in affected) * SLIP_WEEKS / 4.33, -3)
            decide_by = today + timedelta(days=2)
            who = item.waiting_on or "the blocking party"
            out.append(DecisionProposal(
                id=f"DP-{item.key}", workstream_id=m.workstream_id, decide_by=decide_by,
                title=f"Unblock {m.id} '{m.name}'",
                context=(f"{item.key} ({item.title}) is blocked: {item.blocked_reason}. "
                         f"Waiting on {who}. Affects {', '.join(f'{w} {names[w]}' for w in affected)}."),
                options=[
                    Option(label="A", description=f"Escalate to {who} via sponsor, sign-off by {decide_by:%A %d %b}",
                           impact=f"Keeps {m.id} on {m.due:%d %b}. No additional cost."),
                    Option(label="B", description=f"Re-plan {m.id} by {SLIP_WEEKS} weeks",
                           impact=(f"New date {m.due + timedelta(weeks=SLIP_WEEKS):%d %b}. Estimated cost of delay "
                                   f"{currency} {delay_cost:,.0f} (run-rate of {', '.join(affected)}).")),
                    Option(label="C", description="Accept the risk, no action",
                           impact=f"Go-live of {m.id} likely missed; knock-on to {', '.join(dependents) or 'none'}."),
                ],
                recommended="A",
                sources=sig.sources,
            ))
        return out

    def run(self, signals: list[Signal]) -> tuple[list[Signal], list[DecisionProposal]]:
        upstream = self.propagate(signals)
        proposals = self.propose(signals)
        self.store.clear(DecisionProposal, ACTOR)
        self.store.put_many(proposals, ACTOR)
        return upstream, proposals
