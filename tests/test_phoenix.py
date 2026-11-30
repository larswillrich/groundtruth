"""The Phoenix story as executable tests: if these pass, the README is true."""

from pathlib import Path

import pytest

from groundtruth import pipeline
from groundtruth.channels import email, pptx, teams, web
from groundtruth.model import RAG, DecisionProposal, Signal, StatusAssessment
from groundtruth.store import Store
from groundtruth.views import Composer, list_views, load_view

ROOT = Path(__file__).resolve().parents[1]
PHOENIX = ROOT / "demo" / "phoenix"
VIEWS = ROOT / "views"


@pytest.fixture()
def store(tmp_path):
    s = Store(tmp_path / "gt.db")
    pipeline.ingest(s, PHOENIX)
    pipeline.analyze(s, PHOENIX)
    yield s
    s.db.close()


def status(store, ws):
    return store.get(StatusAssessment, f"STATUS-{ws}")


def test_buried_ticket_turns_workstream_red(store):
    a = status(store, "WS07")
    assert a.computed == RAG.RED
    assert any("PHX-4711" in r for r in a.rationale)


def test_watermelon_detected(store):
    """Reported green by humans, computed red from the systems."""
    assert status(store, "WS07").reported == RAG.GREEN
    assert status(store, "WS07").watermelon


def test_risk_propagates_along_dependency(store):
    a = status(store, "WS09")
    assert a.computed == RAG.AMBER
    assert any("D-17" in r for r in a.rationale)


def test_no_false_alarm_for_young_blocker_far_from_deadline(store):
    assert status(store, "WS04").computed == RAG.GREEN


def test_twelve_of_fourteen_on_track(store):
    greens = [a for a in store.all(StatusAssessment) if a.computed == RAG.GREEN]
    assert len(greens) == 12


def test_decision_prepared_with_options(store):
    [p] = store.all(DecisionProposal)
    assert p.recommended == "A" and len(p.options) == 3
    assert p.decide_by.isoformat() == "2027-06-09"


def test_every_signal_has_a_source(store):
    assert all(s.sources for s in store.all(Signal))


def test_meeting_agent_extracts_with_line_references(store):
    from groundtruth.model import Action, Risk

    risks = store.all(Risk)
    assert any(r.severity == "high" and r.workstream_id == "WS07" for r in risks)
    assert all("#L" in r.sources[0].ref for r in risks)
    assert any(a.owner == "R. Costa" and a.due and a.due.isoformat() == "2027-06-04" for a in store.all(Action))


def test_attestation_is_audited(store):
    pipeline.attest(store, "WS07", "R. Costa", "challenged", "Approval expected shortly")
    assert status(store, "WS07").attestation.verdict == "challenged"
    assert store.events(1)[0]["actor"] == "human:R. Costa"


def test_every_view_renders_on_every_channel(store, tmp_path):
    composer = Composer(store)
    for spec in list_views(VIEWS):
        vm = composer.compose(spec)
        assert "<html" in web.render_html(vm, list_views(VIEWS))
        assert pptx.render_bytes(vm)[:2] == b"PK"
        assert b"Subject:" in email.render_eml(vm)
        assert teams.render_card(vm)["type"] == "AdaptiveCard"


def test_channels_show_the_same_truth(store):
    vm = Composer(store).compose(load_view(VIEWS, "steerco"))
    headline = vm["sections"][0]["data"]["text"]
    assert headline.startswith("12 of 14 workstreams on track")
    assert "12 of 14" in email.render_eml(vm).decode()
    assert headline in str(teams.render_card(vm))
