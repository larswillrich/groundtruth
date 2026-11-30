"""Regenerate the synthetic Phoenix exports (Jira, finance, old status templates).

Deterministic (fixed seed). The handful of tickets that carry the story are
hard-coded at the bottom - everything else is realistic background noise.

    python demo/phoenix/generate.py
"""

from __future__ import annotations

import csv
import random
from datetime import date
from pathlib import Path

import yaml

HERE = Path(__file__).parent
rng = random.Random(23)

plan = yaml.safe_load((HERE / "program.yaml").read_text())
start: date = plan["program"]["start"]
as_of: date = plan["program"]["as_of"]
ws_by_id = {w["id"]: w for w in plan["workstreams"]}

VERBS = ["Implement", "Configure", "Test", "Document", "Review", "Automate", "Migrate", "Validate"]
NOUNS = [
    "account mapping", "batch interface", "error handling", "access roles", "reconciliation report",
    "monitoring dashboard", "release pipeline", "data quality checks", "API contract", "cut-over runbook",
    "performance test", "audit logging", "user guide", "rollback procedure", "reference data load",
]

issues: list[dict] = []
counter = 4600


def next_key() -> str:
    global counter
    counter += 1
    return f"PHX-{counter}"


for m in plan["milestones"]:
    n = rng.randint(5, 8)
    if m.get("done"):
        done_share = 1.0
    else:
        elapsed = (as_of - start).days / (m["due"] - start).days
        done_share = min(0.95, elapsed + 0.05)
    for i in range(n):
        points = rng.choice([1, 2, 3, 5, 8])
        status = "done" if i < round(n * done_share) else rng.choice(["todo", "in_progress"])
        issues.append({
            "key": next_key(),
            "summary": f"{rng.choice(VERBS)} {rng.choice(NOUNS)}",
            "workstream": m["workstream_id"],
            "milestone": m["id"],
            "status": status,
            "story_points": points,
            "blocked_since": "",
            "blocked_reason": "",
            "waiting_on": "",
        })

# --- The tickets that carry the story --------------------------------------
issues += [
    {
        "key": "PHX-4711",
        "summary": "Firewall rule for core banking API gateway (prod)",
        "workstream": "WS07",
        "milestone": "M04",
        "status": "blocked",
        "story_points": 3,
        "blocked_since": "2027-06-04",
        "blocked_reason": "Firewall change requires CISO sign-off; request not yet scheduled",
        "waiting_on": "CISO Office",
    },
    {
        "key": "PHX-4712",
        "summary": "Go-live smoke test of API gateway",
        "workstream": "WS07",
        "milestone": "M04",
        "status": "todo",
        "story_points": 2,
        "blocked_since": "", "blocked_reason": "", "waiting_on": "",
    },
    {
        # Blocked, but young and not on the critical path - the engine must NOT over-alarm.
        "key": "PHX-4588",
        "summary": "Clarify mapping of dormant accounts",
        "workstream": "WS04",
        "milestone": "M03",
        "status": "blocked",
        "story_points": 2,
        "blocked_since": "2027-06-02",
        "blocked_reason": "Waiting for business decision on dormant account handling",
        "waiting_on": "Retail Banking",
    },
]

with (HERE / "jira_export.csv").open("w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(issues[0].keys()))
    w.writeheader()
    w.writerows(sorted(issues, key=lambda r: r["key"]))

# --- Finance (SAP CO extract) ----------------------------------------------
variance = {"WS04": 0.09, "WS07": 0.06}
with (HERE / "finance_extract.csv").open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["cost_center", "workstream", "budget_total", "plan_to_date", "actual_to_date", "monthly_burn"])
    for i, ws in enumerate(plan["workstreams"], start=1):
        total = rng.randrange(1_200_000, 6_500_000, 50_000)
        plan_to_date = round(total * 0.42, -3)
        v = variance.get(ws["id"], rng.uniform(-0.04, 0.04))
        actual = round(plan_to_date * (1 + v), -3)
        burn = round(total / 18, -3)
        w.writerow([f"CC-7{i:03d}", ws["id"], total, plan_to_date, actual, burn])

# --- What the humans wrote into last week's status template ----------------
comments = {
    "WS07": "Minor delay on integration, under control.",
    "WS09": "On track.",
    "WS04": "On track, one open business question.",
}
with (HERE / "status_templates.csv").open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["workstream", "rag", "comment", "reported_by", "reported_on"])
    for ws in plan["workstreams"]:
        w.writerow([ws["id"], "green", comments.get(ws["id"], "On track."), ws["lead"], "2027-06-02"])

print(f"wrote {len(issues)} issues, {len(plan['workstreams'])} budget lines and status templates")
