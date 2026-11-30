"""Meeting Agent - turns conversations into decisions, actions and risks.

Every extracted item points back to the transcript line it came from, so a
steering committee member can always ask: "who said that, and when?"
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date, timedelta
from pathlib import Path

from .. import llm
from ..model import Action, Decision, Risk, SourceRef, Workstream
from ..store import Store

ACTOR = "agent:meeting"

_DECISION = re.compile(r"\b(we agreed|we decided|decision:)", re.I)
_ACTION = re.compile(
    r"\b(I'll|I will|we'll|we will)\s+(chase|send|prepare|follow up|check|update|schedule|draft|book|organise|organize)\b",
    re.I,
)
_RISK = re.compile(r"\b(risk|at risk|concern|could delay|blocker|blocked)\b", re.I)
_HIGH = re.compile(r"\b(go-live|critical|at risk)\b", re.I)
_DUE_ISO = re.compile(r"\bby (\d{4}-\d{2}-\d{2})\b")
_DUE_DAY = re.compile(r"\bby (monday|tuesday|wednesday|thursday|friday)\b", re.I)
_DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday"]


@dataclass
class Transcript:
    path: Path
    title: str
    held_on: date
    workstream_id: str | None
    lines: list[tuple[int, str, str]] = field(default_factory=list)  # (line no, speaker, text)


def parse_transcript(path: Path) -> Transcript:
    title, held_on, ws = path.stem, None, None
    lines = []
    for no, raw in enumerate(path.read_text().splitlines(), start=1):
        line = raw.strip()
        if line.startswith("# "):
            title = line[2:]
        elif line.lower().startswith("date:"):
            held_on = date.fromisoformat(line.split(":", 1)[1].strip())
        elif line.lower().startswith("workstream:"):
            ws = line.split(":", 1)[1].strip()
        elif ":" in line and not line.lower().startswith("participants:"):
            speaker, text = line.split(":", 1)
            lines.append((no, speaker.strip(), text.strip()))
    if held_on is None:
        raise ValueError(f"{path}: missing 'Date:' header")
    return Transcript(path, title, held_on, ws, lines)


def _due(text: str, held_on: date) -> date | None:
    if m := _DUE_ISO.search(text):
        return date.fromisoformat(m.group(1))
    if m := _DUE_DAY.search(text):
        target = _DAYS.index(m.group(1).lower())
        delta = (target - held_on.weekday()) % 7 or 7
        return held_on + timedelta(days=delta)
    return None


def _sentence(text: str, pattern: re.Pattern) -> str:
    """Keep only the sentence that carries the signal."""
    for s in re.split(r"(?<=[.!?])\s+", text):
        if pattern.search(s):
            return s
    return text


def _shorten(text: str, limit: int = 110) -> str:
    text = text.rstrip(".")
    return text if len(text) <= limit else text[: limit - 1].rsplit(" ", 1)[0] + "…"


class MeetingAgent:
    def __init__(self, store: Store, use_llm: bool = False):
        self.store = store
        self.use_llm = use_llm
        self.lead_to_ws = {w.lead: w.id for w in store.all(Workstream)}

    def run(self, folder: Path) -> dict[str, int]:
        counts = {"decisions": 0, "actions": 0, "risks": 0}
        for path in sorted(folder.glob("*.md")):
            t = parse_transcript(path)
            items = self._extract_llm(t) if self.use_llm else self._extract_rules(t)
            for item in items:
                self.store.put(item, ACTOR, detail=f"extracted from {path.name}")
                counts[{"decision": "decisions", "action": "actions", "risk": "risks"}[item.kind]] += 1
        self.store.commit()
        return counts

    # --- helpers -----------------------------------------------------------

    def _src(self, t: Transcript, line: int, text: str) -> list[SourceRef]:
        return [SourceRef(system="meeting", ref=f"{t.path.name}#L{line}", excerpt=f"{t.title}: {text}")]

    def _ws(self, t: Transcript, speaker: str) -> str | None:
        return t.workstream_id or self.lead_to_ws.get(speaker)

    def _id(self, prefix: str, t: Transcript, line: int) -> str:
        return f"{prefix}-{t.held_on:%Y%m%d}-{t.path.stem.split('_', 1)[-1]}-L{line}"

    # --- deterministic extraction (offline default) ------------------------

    def _extract_rules(self, t: Transcript) -> list:
        out = []
        for no, speaker, text in t.lines:
            src, ws = self._src(t, no, text), self._ws(t, speaker)
            if _DECISION.search(text):
                title = re.split(r"decision:|we agreed:?|we decided:?", text, flags=re.I)[-1].strip(" :,")
                out.append(Decision(id=self._id("DEC", t, no), title=_shorten(title[:1].upper() + title[1:]),
                                    decided_on=t.held_on, made_by=speaker, workstream_id=ws, sources=src))
            elif _ACTION.search(text):
                out.append(Action(id=self._id("ACT", t, no), title=_shorten(_sentence(text, _ACTION)), owner=speaker,
                                  due=_due(text, t.held_on), workstream_id=ws, sources=src))
            elif _RISK.search(text):
                out.append(Risk(id=self._id("RSK", t, no), title=_shorten(_sentence(text, _RISK)), workstream_id=ws,
                                severity="high" if _HIGH.search(text) else "medium",
                                owner=speaker, origin="meeting", sources=src))
        return out

    # --- LLM extraction (--llm) --------------------------------------------

    _SCHEMA = {
        "type": "object",
        "additionalProperties": False,
        "required": ["decisions", "actions", "risks"],
        "properties": {
            "decisions": {"type": "array", "items": {
                "type": "object", "additionalProperties": False,
                "required": ["line", "title", "made_by"],
                "properties": {"line": {"type": "integer"}, "title": {"type": "string"},
                               "made_by": {"type": "string"}}}},
            "actions": {"type": "array", "items": {
                "type": "object", "additionalProperties": False,
                "required": ["line", "title", "owner", "due"],
                "properties": {"line": {"type": "integer"}, "title": {"type": "string"},
                               "owner": {"type": "string"},
                               "due": {"type": ["string", "null"], "description": "ISO date or null"}}}},
            "risks": {"type": "array", "items": {
                "type": "object", "additionalProperties": False,
                "required": ["line", "title", "severity", "mitigation", "owner"],
                "properties": {"line": {"type": "integer"}, "title": {"type": "string"},
                               "severity": {"type": "string", "enum": ["low", "medium", "high"]},
                               "mitigation": {"type": ["string", "null"]},
                               "owner": {"type": "string"}}}},
        },
    }

    def _extract_llm(self, t: Transcript) -> list:
        numbered = "\n".join(f"L{no} {speaker}: {text}" for no, speaker, text in t.lines)
        result = llm.structured(
            system=(
                "You are the meeting agent of a programme management office. Extract only what was "
                "actually said: decisions taken, actions someone committed to, and risks raised. "
                "Use the line number (Lx) where each item is stated. Write titles as short, neutral "
                "statements. Resolve relative due dates against the meeting date. If a mitigation "
                "was mentioned for a risk, include it; otherwise null."
            ),
            prompt=f"Meeting: {t.title}\nDate: {t.held_on.isoformat()}\n\n{numbered}",
            schema=self._SCHEMA,
        )
        speakers = {no: s for no, s, _ in t.lines}
        texts = {no: x for no, _, x in t.lines}
        out = []
        for d in result["decisions"]:
            out.append(Decision(id=self._id("DEC", t, d["line"]), title=d["title"], decided_on=t.held_on,
                                made_by=d["made_by"], workstream_id=self._ws(t, d["made_by"]),
                                sources=self._src(t, d["line"], texts.get(d["line"], ""))))
        for a in result["actions"]:
            out.append(Action(id=self._id("ACT", t, a["line"]), title=a["title"], owner=a["owner"],
                              due=date.fromisoformat(a["due"]) if a["due"] else None,
                              workstream_id=self._ws(t, a["owner"]),
                              sources=self._src(t, a["line"], texts.get(a["line"], ""))))
        for r in result["risks"]:
            speaker = speakers.get(r["line"], r["owner"])
            out.append(Risk(id=self._id("RSK", t, r["line"]), title=r["title"], severity=r["severity"],
                            mitigation=r["mitigation"], owner=r["owner"], origin="meeting",
                            workstream_id=self._ws(t, speaker),
                            sources=self._src(t, r["line"], texts.get(r["line"], ""))))
        return out
