"""The Ground Truth Model - the canonical PMO data model.

Every object a PMO cares about lives here exactly once. Source systems (Jira,
SAP, meeting transcripts, ...) are mapped *into* this model; channels
(web cockpit, PowerPoint, e-mail, Teams) only ever read *from* it.

Every entity carries `sources`: a trail back to where the fact came from.
No number without a source.
"""

from __future__ import annotations

from datetime import date, datetime
from enum import Enum
from typing import ClassVar, Literal

from pydantic import BaseModel, Field


class RAG(str, Enum):
    GREEN = "green"
    AMBER = "amber"
    RED = "red"

    @property
    def rank(self) -> int:
        return {"green": 0, "amber": 1, "red": 2}[self.value]

    @staticmethod
    def worst(values: list["RAG"]) -> "RAG":
        return max(values, key=lambda v: v.rank, default=RAG.GREEN)


class SourceRef(BaseModel):
    """Points back to the system of record. The audit trail of every fact."""

    system: str  # e.g. "jira", "sap", "meeting", "program-plan", "status-template"
    ref: str  # e.g. "PHX-4711", "transcripts/ws07-standup.md#L12"
    excerpt: str | None = None

    def label(self) -> str:
        return f"{self.system}:{self.ref}"


class Entity(BaseModel):
    kind: ClassVar[str] = "entity"
    id: str
    sources: list[SourceRef] = Field(default_factory=list)


# --- Structure --------------------------------------------------------------


class Program(Entity):
    kind: ClassVar[str] = "program"
    name: str
    sponsor: str
    start: date
    as_of: date
    currency: str = "EUR"
    description: str = ""


class Workstream(Entity):
    kind: ClassVar[str] = "workstream"
    name: str
    lead: str
    status_owner: str


class Milestone(Entity):
    kind: ClassVar[str] = "milestone"
    name: str
    workstream_id: str
    due: date
    critical: bool = False
    done: bool = False


class Dependency(Entity):
    """`workstream_id` depends on `milestone_id` (owned by another workstream)."""

    kind: ClassVar[str] = "dependency"
    workstream_id: str
    milestone_id: str
    description: str = ""


# --- Delivery & money (mapped from Jira / SAP) ------------------------------


class WorkItem(Entity):
    kind: ClassVar[str] = "work_item"
    key: str
    title: str
    workstream_id: str
    milestone_id: str | None = None
    status: Literal["todo", "in_progress", "blocked", "done"]
    points: int = 1
    blocked_since: date | None = None
    blocked_reason: str | None = None
    waiting_on: str | None = None


class BudgetLine(Entity):
    kind: ClassVar[str] = "budget_line"
    workstream_id: str
    total_budget: float
    planned_to_date: float
    actual_to_date: float
    monthly_burn: float

    @property
    def variance_pct(self) -> float:
        if not self.planned_to_date:
            return 0.0
        return (self.actual_to_date - self.planned_to_date) / self.planned_to_date * 100


# --- RAID & governance (mapped from meetings, or created by agents) ---------


class Risk(Entity):
    kind: ClassVar[str] = "risk"
    title: str
    workstream_id: str | None = None
    severity: Literal["low", "medium", "high"] = "medium"
    mitigation: str | None = None
    owner: str | None = None
    origin: Literal["meeting", "agent", "manual"] = "manual"


class Decision(Entity):
    kind: ClassVar[str] = "decision"
    title: str
    decided_on: date
    made_by: str | None = None
    workstream_id: str | None = None


class Action(Entity):
    kind: ClassVar[str] = "action"
    title: str
    owner: str | None = None
    due: date | None = None
    done: bool = False
    workstream_id: str | None = None


class ReportedStatus(Entity):
    """What a human wrote into the old status template. Kept for comparison."""

    kind: ClassVar[str] = "reported_status"
    workstream_id: str
    rag: RAG
    comment: str = ""
    reported_by: str
    reported_on: date


# --- Computed by agents -----------------------------------------------------


class Signal(Entity):
    """An observation an agent derived from the ground truth."""

    kind: ClassVar[str] = "signal"
    workstream_id: str
    rule: str
    severity: RAG
    message: str
    milestone_id: str | None = None


class Attestation(BaseModel):
    by: str
    verdict: Literal["confirmed", "challenged"]
    comment: str = ""
    at: datetime


class StatusAssessment(Entity):
    """Status is computed, not reported. Humans confirm or challenge it."""

    kind: ClassVar[str] = "status_assessment"
    workstream_id: str
    computed: RAG
    rationale: list[str] = Field(default_factory=list)
    signal_ids: list[str] = Field(default_factory=list)
    reported: RAG | None = None
    attestation: Attestation | None = None

    @property
    def watermelon(self) -> bool:
        """Green on the outside, red on the inside."""
        return self.reported is not None and self.reported.rank < self.computed.rank


class Option(BaseModel):
    label: str
    description: str
    impact: str


class DecisionProposal(Entity):
    """A decision an agent prepares for a human body (e.g. the steering committee)."""

    kind: ClassVar[str] = "decision_proposal"
    title: str
    context: str
    workstream_id: str
    options: list[Option]
    recommended: str
    decide_by: date


ENTITY_TYPES: list[type[Entity]] = [
    Program,
    Workstream,
    Milestone,
    Dependency,
    WorkItem,
    BudgetLine,
    Risk,
    Decision,
    Action,
    ReportedStatus,
    Signal,
    StatusAssessment,
    DecisionProposal,
]

KINDS: dict[str, type[Entity]] = {t.kind: t for t in ENTITY_TYPES}
