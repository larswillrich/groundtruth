"""Web channel - the reference cockpit.

Two modes:
- `export_static()` writes plain HTML files (host anywhere, e.g. SharePoint).
- `serve()` runs a small live server: views are composed on every request
  from the central store, status owners confirm/challenge in the browser, and
  every other channel (PowerPoint, e-mail, Teams, JSON) is one click away -
  rendered from the very same view.

The cockpit is deliberately a *reference*: clients will embed views into
their own portal, Teams tab or Confluence page via the JSON API.
"""

from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from jinja2 import Environment, PackageLoader, select_autoescape

from .. import pipeline
from ..store import Store
from ..views import Composer, list_views, load_view

_env = Environment(loader=PackageLoader("groundtruth.channels", "templates"),
                   autoescape=select_autoescape(["html", "j2"]))


def render_html(vm: dict, views: list[dict], interactive: bool = False, static: bool = False) -> str:
    link = (lambda v: f"{v}.html") if static else (lambda v: f"/views/{v}")
    return _env.get_template("cockpit.html.j2").render(
        vm=vm, views=views, interactive=interactive, exports=not static, link=link)


def export_static(store: Store, views_dir: Path, out: Path) -> list[Path]:
    out.mkdir(parents=True, exist_ok=True)
    views = list_views(views_dir)
    composer = Composer(store)
    written = []
    for spec in views:
        path = out / f"{spec['id']}.html"
        path.write_text(render_html(composer.compose(spec), views, static=True))
        written.append(path)
    first = views[0]["id"] if not (views_dir / "steerco.yaml").exists() else "steerco"
    (out / "index.html").write_text(f'<meta http-equiv="refresh" content="0; url={first}.html">')
    return written


def serve(db_path: Path, views_dir: Path, host: str = "127.0.0.1", port: int = 8765) -> None:
    from . import email as email_channel
    from . import pptx as pptx_channel
    from . import teams as teams_channel

    class Handler(BaseHTTPRequestHandler):
        def _send(self, body: bytes, ctype: str, status: int = 200, filename: str | None = None):
            self.send_response(status)
            self.send_header("Content-Type", ctype)
            if filename:
                self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
            self.end_headers()
            self.wfile.write(body)

        def _compose(self, store: Store, view_id: str) -> dict:
            return Composer(store).compose(load_view(views_dir, view_id))

        def do_GET(self):  # noqa: N802
            url = urlparse(self.path)
            parts = [p for p in url.path.split("/") if p]
            store = Store(db_path)
            try:
                if not parts:
                    self.send_response(302)
                    self.send_header("Location", "/views/steerco")
                    self.end_headers()
                elif parts[0] == "views" and len(parts) == 2:
                    vm = self._compose(store, parts[1])
                    self._send(render_html(vm, list_views(views_dir), interactive=True).encode(), "text/html; charset=utf-8")
                elif parts[:2] == ["api", "views"] and len(parts) == 3:
                    self._send(json.dumps(self._compose(store, parts[2]), indent=2).encode(), "application/json")
                elif parts[0] == "export" and len(parts) == 2:
                    view_id, _, ext = parts[1].partition(".")
                    vm = self._compose(store, view_id)
                    if ext == "pptx":
                        self._send(pptx_channel.render_bytes(vm), "application/vnd.openxmlformats-officedocument.presentationml.presentation", filename=f"{view_id}.pptx")
                    elif ext == "eml":
                        self._send(email_channel.render_eml(vm, cockpit_url=f"http://{host}:{port}/views/{view_id}"), "message/rfc822", filename=f"{view_id}.eml")
                    elif ext == "teams.json":
                        self._send(json.dumps(teams_channel.render_card(vm, f"http://{host}:{port}/views/{view_id}"), indent=2).encode(), "application/json")
                    else:
                        self._send(b"unknown channel", "text/plain", 404)
                else:
                    self._send(b"not found", "text/plain", 404)
            except FileNotFoundError:
                self._send(b"view not found", "text/plain", 404)
            finally:
                store.db.close()

        def do_POST(self):  # noqa: N802
            url = urlparse(self.path)
            parts = [p for p in url.path.split("/") if p]
            if len(parts) != 2 or parts[0] != "attest":
                return self._send(b"not found", "text/plain", 404)
            length = int(self.headers.get("Content-Length", 0))
            form = {k: v[0] for k, v in parse_qs(self.rfile.read(length).decode()).items()}
            verdict, comment = form.get("verdict", ""), form.get("comment", "").strip()
            if verdict not in ("confirmed", "challenged") or (verdict == "challenged" and not comment):
                return self._send(b"A challenge needs a reason.", "text/plain", 400)
            store = Store(db_path)
            try:
                pipeline.attest(store, parts[1], by=form.get("by", "unknown"), verdict=verdict, comment=comment)
            finally:
                store.db.close()
            view = parse_qs(url.query).get("view", ["steerco"])[0]
            self.send_response(303)
            self.send_header("Location", f"/views/{view}")
            self.end_headers()

        def log_message(self, fmt, *args):
            pass

    print(f"GROUNDTRUTH cockpit on http://{host}:{port}  (Ctrl+C to stop)")
    ThreadingHTTPServer((host, port), Handler).serve_forever()
