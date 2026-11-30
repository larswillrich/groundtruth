"""groundtruth - command line.

    groundtruth demo                      # Phoenix end-to-end: ingest, agents, all channels
    groundtruth ingest demo/phoenix       # load exports into the central store
    groundtruth analyze demo/phoenix      # run agents (add --llm for Claude extraction)
    groundtruth publish steerco --channel pptx
    groundtruth attest WS07 --by "R. Costa" --challenge "Approval expected shortly"
    groundtruth serve                     # live cockpit on http://127.0.0.1:8765
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from . import pipeline
from .channels import CHANNELS
from .llm import LLMUnavailable
from .store import Store
from .views import Composer, list_views, load_view

DEFAULT_DB = os.environ.get("GROUNDTRUTH_DB", "groundtruth.db")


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


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="groundtruth", description="The agentic PMO: one ground truth, many channels.")
    ap.add_argument("--db", default=DEFAULT_DB, help="central store (SQLite file)")
    ap.add_argument("--views", default="views", help="folder with view templates (*.yaml)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("demo", help="run the Phoenix demo end-to-end")
    p.add_argument("--folder", default="demo/phoenix")
    p.add_argument("--out", default="out")
    p.add_argument("--llm", action="store_true", help="use Claude for meeting extraction")

    p = sub.add_parser("ingest", help="load a program folder into the store")
    p.add_argument("folder")

    p = sub.add_parser("analyze", help="run the agents")
    p.add_argument("folder", nargs="?", help="program folder (for transcripts)")
    p.add_argument("--llm", action="store_true")

    p = sub.add_parser("publish", help="render a view to a channel")
    p.add_argument("view")
    p.add_argument("--channel", choices=CHANNELS, default="web")
    p.add_argument("--out", default="out")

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
    views_dir = Path(args.views)

    if args.cmd == "schema":
        from .model import KINDS

        out = Path(args.out)
        out.mkdir(parents=True, exist_ok=True)
        for kind, cls in KINDS.items():
            (out / f"{kind}.schema.json").write_text(json.dumps(cls.model_json_schema(), indent=2))
        print(f"wrote {len(KINDS)} schemas to {out}/")
        return 0

    if args.cmd == "views":
        for v in list_views(views_dir):
            print(f"{v['id']:<10} {v['title']:<32} {', '.join(s['type'] for s in v['sections'])}")
        return 0

    if args.cmd == "serve":
        from .channels.web import serve

        serve(Path(args.db), views_dir, args.host, args.port)
        return 0

    if args.cmd == "demo":
        Path(args.db).unlink(missing_ok=True)

    store = Store(args.db)
    try:
        if args.cmd in ("ingest", "demo"):
            folder = Path(args.folder)
            print("① Ingest   ", pipeline.ingest(store, folder))
        if args.cmd in ("analyze", "demo"):
            folder = Path(args.folder) if args.folder else None
            report = pipeline.analyze(store, folder, use_llm=args.llm)
            print("② Agents   ", report)
        if args.cmd == "demo":
            _simulate_owner_feedback(store)
            print("③ Owners    12 confirmed, WS07 challenged (simulated)")
            out = Path(args.out)
            for ch in CHANNELS:
                for view in ("steerco",) if ch != "web" else ("all views",):
                    path = _publish(store, views_dir, "steerco", ch, out)
                    print(f"④ Channel   {ch:<6} {view:<10} -> {path}")
            print(f"\nOne store, five channels. Live cockpit: groundtruth --db {args.db} serve")
        if args.cmd == "publish":
            print(_publish(store, views_dir, args.view, args.channel, Path(args.out)))
        if args.cmd == "attest":
            verdict = "confirmed" if args.confirm else "challenged"
            a = pipeline.attest(store, args.workstream, args.by, verdict, args.challenge or "")
            print(f"{a.workstream_id}: computed {a.computed.value}, {verdict} by {args.by}")
    except LLMUnavailable as exc:
        print(f"LLM unavailable: {exc}\nRun without --llm for the deterministic agents.", file=sys.stderr)
        return 2
    finally:
        store.db.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
