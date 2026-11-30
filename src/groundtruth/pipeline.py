"""Orchestration: ingest -> agents -> ground truth. Channels come after."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from .agents import EarlyWarningAgent, MeetingAgent, StatusEngine
from .connectors import ingest_folder
from .model import Attestation, StatusAssessment
from .store import Store


def ingest(store: Store, folder: Path) -> dict[str, int]:
    return ingest_folder(store, folder)


def analyze(store: Store, folder: Path | None = None, use_llm: bool = False) -> dict:
    report: dict = {}
    if folder and (folder / "raid.yaml").exists():
        # RAID was extracted upstream (by a person or the host coding agent).
        report["meeting"] = "raid.yaml provided - built-in transcript extraction skipped"
    elif folder and (folder / "transcripts").is_dir():
        report["meeting"] = MeetingAgent(store, use_llm=use_llm).run(folder / "transcripts")
    engine = StatusEngine(store)
    upstream, proposals = EarlyWarningAgent(store).run(engine.signals())
    assessments = engine.run(extra_signals=upstream)
    report["status"] = {rag: sum(a.computed.value == rag for a in assessments) for rag in ("green", "amber", "red")}
    report["watermelons"] = [a.workstream_id for a in assessments if a.watermelon]
    report["decision_proposals"] = len(proposals)
    return report


def attest(store: Store, workstream_id: str, by: str, verdict: str, comment: str = "") -> StatusAssessment:
    """A status owner confirms or challenges the computed status. Audited."""
    a = store.get(StatusAssessment, f"STATUS-{workstream_id}")
    if a is None:
        raise KeyError(workstream_id)
    a.attestation = Attestation(by=by, verdict=verdict, comment=comment, at=datetime.now(timezone.utc))
    store.put(a, actor=f"human:{by}", detail=f"{verdict}: {comment}" if comment else verdict)
    store.commit()
    return a
