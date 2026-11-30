"""The 'host agent' path: init a workspace, write files like Claude Code/Codex would, validate, run."""

import shutil
from pathlib import Path

import yaml

from groundtruth import pipeline
from groundtruth.cli import main
from groundtruth.connectors import validate_folder
from groundtruth.model import Risk, StatusAssessment
from groundtruth.resources import default_dir
from groundtruth.store import Store


def test_bundled_defaults_are_found():
    assert (default_dir("views") / "steerco.yaml").exists()
    assert (default_dir("demo") / "program.yaml").exists()


def test_init_scaffolds_workspace(tmp_path):
    ws = tmp_path / "prog"
    assert main(["init", str(ws)]) == 0
    for f in ("program.yaml", "README.md", "views/steerco.yaml", "raw/README.md"):
        assert (ws / f).exists()
    ok, problems = validate_folder(ws)
    assert not problems, problems


def _phoenix_with_raid(tmp_path) -> Path:
    ws = tmp_path / "phx"
    shutil.copytree(default_dir("demo"), ws)
    shutil.rmtree(ws / "transcripts")
    (ws / "raid.yaml").write_text(yaml.safe_dump({
        "risks": [{"title": "Q2 go-live at risk without CISO sign-off", "severity": "high", "mitigation": None,
                   "owner": "B. Schulz", "workstream": "WS07",
                   "source": {"system": "meeting", "ref": "2027-06-03_ws07-standup.md#L10"}}],
        "actions": [{"title": "Chase security team", "owner": "R. Costa", "due": "2027-06-04",
                     "workstream": "WS07", "source": {"system": "meeting", "ref": "2027-06-03_ws07-standup.md#L11"}}],
    }))
    return ws


def test_raid_yaml_from_host_agent_drives_the_engine(tmp_path):
    ws = _phoenix_with_raid(tmp_path)
    assert validate_folder(ws)[1] == []
    store = Store(tmp_path / "gt.db")
    pipeline.ingest(store, ws)
    report = pipeline.analyze(store, ws)
    assert "raid.yaml provided" in report["meeting"]
    assert store.all(Risk)[0].sources[0].ref.endswith("#L10")
    ws07 = store.get(StatusAssessment, "STATUS-WS07")
    assert any("without mitigation" in r for r in ws07.rationale)


def test_validate_catches_unsourced_items_and_bad_references(tmp_path):
    ws = _phoenix_with_raid(tmp_path)
    (ws / "raid.yaml").write_text(yaml.safe_dump({
        "risks": [{"title": "Something feels off", "workstream": "WS99"}]}))
    _, problems = validate_folder(ws)
    assert any("WS99" in p for p in problems)
    assert any("no source" in p for p in problems)


def test_cli_validate_exit_code(tmp_path):
    ws = tmp_path / "empty"
    ws.mkdir()
    assert main(["validate", str(ws)]) == 1
