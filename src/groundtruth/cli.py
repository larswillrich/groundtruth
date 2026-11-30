"""groundtruth - command line.

    groundtruth demo                      # Phoenix end-to-end: ingest, agents, all channels
    groundtruth init my-programme         # scaffold a workspace for a real programme
    groundtruth validate my-programme     # check files against the import format
    groundtruth ingest my-programme       # load files into the central store
    groundtruth analyze my-programme      # run the agents
    groundtruth publish steerco --channel pptx
    groundtruth attest WS07 --by "R. Costa" --challenge "Approval expected shortly"
    groundtruth serve                     # live cockpit on http://127.0.0.1:8765
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from pathlib import Path

from . import __version__, pipeline
from .channels import CHANNELS
from .connectors import validate_folder
from .llm import LLMUnavailable
from .resources import default_dir, resolve_views
from .store import Store
from .views import Composer, list_views, load_view

DEFAULT_DB = os.environ.get("GROUNDTRUTH_DB", "groundtruth.db")

PROGRAM_TEMPLATE = """\
# GROUNDTRUTH programme plan - the backbone of the ground truth.
# Fill in (or let your coding agent derive it from Jira epics / fix versions).
# Import format: https://github.com/larswillrich/groundtruth/blob/main/skills/groundtruth/references/import-format.md

program:
  id: PRG                       # short prefix, e.g. PHX
  name: "My Programme"
  sponsor: "Sponsor role"
  start: 2027-01-04
  as_of: 2027-06-07             # the reporting date ("today" for the engine)
  currency: EUR
  description: ""

workstreams:
  - { id: WS01, name: "Workstream one", lead: "First Lead", status_owner: "First Lead" }

milestones:
  - { id: M01, workstream_id: WS01, name: "First milestone", due: 2027-09-30, critical: true }

dependencies: []
  # - { id: D-01, workstream_id: WS02, milestone_id: M01, description: "WS02 needs M01" }
"""

WORKSPACE_README = """\
# GROUNDTRUTH workspace

This folder is the ground truth for one programme.

| File | What goes in | Required |
|---|---|---|
| `program.yaml` | Workstreams, milestones, dependencies | yes |
| `jira_export.csv` | Work items in the GROUNDTRUTH import format | recommended |
| `finance_extract.csv` | Budget per workstream (SAP CO or Excel) | optional |
| `status_templates.csv` | What leads *reported* (for the watermelon check) | optional |
| `raid.yaml` | Decisions, actions, risks, each with a source | optional |
| `transcripts/*.md` | Meeting transcripts | optional |
| `raw/` | Your original exports, untouched; conversion scripts live here too | - |
| `views/` | View templates: copy, edit, reorder sections | - |

Weekly routine: refresh the raw exports, then ask your coding agent
*"update GROUNDTRUTH"*, or run: `groundtruth validate . && groundtruth ingest . && groundtruth analyze . && groundtruth publish steerco --channel pptx`
"""


def _publish(store: Store, views_dir: Path, view_id: str, channel: str, out: Path) -> Path:
    from .channels import email, pptx, teams, web

    out.mkdir(parents=True, exist_ok=True)
    if channel == "web":
        web.export_static(store, views_dir, out / "web")
        return out / "web" / f"{view_id}.html"
    vm = Composer(store).compose(load_view(views_dir, view_id))
    if channel == "pptx":
        return pptx.render(vm, out / f"{view_id}.pptx")
    target = {"email": f"{view_id}.eml", "teams": f"{view_id}.teams.json", "json": f"{view_id}.json"}[channel]
    path = out / target
    if channel == "email":
        path.write_bytes(email.render_eml(vm))
    elif channel == "teams":
        path.write_text(json.dumps(teams.render_card(vm), indent=2))
    else:
        path.write_text(json.dumps(vm, indent=2))
    return path


def _simulate_owner_feedback(store: Store) -> None:
    """Demo only: status owners react to the computed status."""
    from .model import RAG, StatusAssessment, Workstream

    owners = {w.id: w.status_owner for w in store.all(Workstream)}
    for a in store.all(StatusAssessment):
        if a.workstream_id == "WS07":
            pipeline.attest(store, "WS07", owners["WS07"], "challenged",
                            "Firewall approval is expected shortly, minor delay only.")
        elif a.computed == RAG.GREEN:
            pipeline.attest(store, a.workstream_id, owners[a.workstream_id], "confirmed")


def _init(target: Path) -> None:
    if (target / "program.yaml").exists():
        print(f"{target} already contains a program.yaml - nothing overwritten.")
        return
    for sub in ("raw", "transcripts"):
        (target / sub).mkdir(parents=True, exist_ok=True)
    shutil.copytree(default_dir("views"), target / "views", dirs_exist_ok=True)
    (target / "program.yaml").write_text(PROGRAM_TEMPLATE)
    (target / "README.md").write_text(WORKSPACE_README)
    (target / "raw" / "README.md").write_text(
        "Drop original exports here (Jira CSV, SAP/Excel budget, status templates).\n"
        "Keep them untouched. Conversion scripts into the import format live next to them.\n")
    (target / ".gitignore").write_text("groundtruth.db\nout/\n")
    print(f"Workspace ready: {target}/\n  next: put exports into {target}/raw/, then fill program.yaml\n"
          f"  then: cd {target} && groundtruth validate .")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="groundtruth", description="The agentic PMO: one ground truth, many channels.")
    ap.add_argument("--version", action="version", version=f"groundtruth {__version__}")
    ap.add_argument("--db", default=DEFAULT_DB, help="central store (SQLite file)")
    ap.add_argument("--views", default=None, help="view templates folder (default: ./views, else bundled)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("demo", help="run the Phoenix demo end-to-end")
    p.add_argument("--folder", default=None, help="default: bundled Phoenix demo")
    p.add_argument("--out", default="out")
    p.add_argument("--llm", action="store_true", help="use Claude API for meeting extraction")

    p = sub.add_parser("init", help="scaffold a workspace for a real programme")
    p.add_argument("folder")

    p = sub.add_parser("validate", help="check a programme folder against the import format")
    p.add_argument("folder", nargs="?", default=".")

    p = sub.add_parser("ingest", help="load a programme folder into the store")
    p.add_argument("folder", nargs="?", default=".")

    p = sub.add_parser("analyze", help="run the agents")
    p.add_argument("folder", nargs="?", default=".", help="programme folder (for transcripts / raid.yaml)")
    p.add_argument("--llm", action="store_true")

    p = sub.add_parser("publish", help="render a view to a channel")
    p.add_argument("view")
    p.add_argument("--channel", choices=CHANNELS, default="web")
    p.add_argument("--out", default="out")
    p.add_argument("--stdout", action="store_true", help="print the view model as JSON (for agents)")

    p = sub.add_parser("attest", help="confirm or challenge a computed status")
    p.add_argument("workstream")
    p.add_argument("--by", required=True)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--confirm", action="store_true")
    g.add_argument("--challenge", metavar="REASON")

    p = sub.add_parser("serve", help="run the live cockpit")
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8765)

    sub.add_parser("views", help="list view templates")
    p = sub.add_parser("schema", help="export the Ground Truth Model as JSON Schema")
    p.add_argument("--out", default="schema")

    args = ap.parse_args(argv)
    views_dir = resolve_views(args.views)

    if args.cmd == "schema":
        from .model import KINDS

        out = Path(args.out)
        out.mkdir(parents=True, exist_ok=True)
        for kind, cls in KINDS.items():
            (out / f"{kind}.schema.json").write_text(json.dumps(cls.model_json_schema(), indent=2))
        print(f"wrote {len(KINDS)} schemas to {out}/")
        return 0
    if args.cmd == "init":
        _init(Path(args.folder))
        return 0
    if args.cmd == "validate":
        ok, problems = validate_folder(Path(args.folder))
        for line in ok:
            print(f"✓ {line}")
        for line in problems:
            print(f"✗ {line}")
        print("valid" if not problems else f"{len(problems)} problem(s)")
        return 0 if not problems else 1
    if args.cmd == "views":
        print(f"(from {views_dir})")
        for v in list_views(views_dir):
            print(f"{v['id']:<10} {v['title']:<32} {', '.join(s['type'] for s in v['sections'])}")
        return 0
    if args.cmd == "serve":
        from .channels.web import serve

        serve(Path(args.db), views_dir, args.host, args.port)
        return 0

    if args.cmd == "demo":
        Path(args.db).unlink(missing_ok=True)
        args.folder = args.folder or str(default_dir("demo"))

    store = Store(args.db)
    try:
        if args.cmd in ("ingest", "demo"):
            print("① Ingest   ", pipeline.ingest(store, Path(args.folder)))
        if args.cmd in ("analyze", "demo"):
            report = pipeline.analyze(store, Path(args.folder), use_llm=args.llm)
            print("② Agents   ", report)
        if args.cmd == "demo":
            _simulate_owner_feedback(store)
            print("③ Owners    12 confirmed, WS07 challenged (simulated)")
            out = Path(args.out)
            for ch in CHANNELS:
                path = _publish(store, views_dir, "steerco", ch, out)
                print(f"④ Channel   {ch:<6} {'all views' if ch == 'web' else 'steerco':<10} -> {path}")
            print(f"\nOne store, five channels. Live cockpit: groundtruth --db {args.db} serve")
        if args.cmd == "publish":
            if args.stdout:
                print(json.dumps(Composer(store).compose(load_view(views_dir, args.view)), indent=2))
            else:
                print(_publish(store, views_dir, args.view, args.channel, Path(args.out)))
        if args.cmd == "attest":
            verdict = "confirmed" if args.confirm else "challenged"
            a = pipeline.attest(store, args.workstream, args.by, verdict, args.challenge or "")
            print(f"{a.workstream_id}: computed {a.computed.value}, {verdict} by {args.by}")
    except LLMUnavailable as exc:
        print(f"LLM unavailable: {exc}\nRun without --llm for the deterministic agents.", file=sys.stderr)
        return 2
    except IndexError:
        print("The store is empty. Run `groundtruth ingest <folder>` and `groundtruth analyze <folder>` first.",
              file=sys.stderr)
        return 1
    finally:
        store.db.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
