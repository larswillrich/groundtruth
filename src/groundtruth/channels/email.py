"""E-mail channel - a notification, not a report.

The mail carries the headline, the numbers and the decisions, then links to
the live view. Nobody should forward a mail to find out what is true.
Writes an .eml file; sending is left to the client's mail infrastructure.
"""

from __future__ import annotations

from email.message import EmailMessage
from html import escape


def _html(vm: dict, cockpit_url: str | None) -> str:
    parts = [f"<h2 style='margin:0 0 4px'>{escape(vm['view']['title'])}</h2>",
             f"<p style='color:#5b6472;margin:0 0 16px'>{escape(vm['program']['name'])} · data as of {vm['program']['as_of']}</p>"]
    colors = {"green": "#15803d", "amber": "#b45309", "red": "#b91c1c", "neutral": "#5b6472"}
    for sec in vm["sections"]:
        t, d = sec["type"], sec["data"]
        if t == "headline":
            parts.append(f"<p style='font-size:16px;border-left:4px solid #0f766e;padding-left:12px'>{escape(d['text'])}</p>")
        elif t == "kpis":
            cells = "".join(
                f"<td style='padding:8px 14px;border:1px solid #e3e6eb'><div style='font-size:22px;font-weight:700;color:{colors.get(k['tone'], '#14181f')}'>{escape(k['value'])}</div>"
                f"<div style='font-size:12px;color:#5b6472'>{escape(k['label'])}</div></td>" for k in d)
            parts.append(f"<table style='border-collapse:collapse;margin:8px 0 16px'><tr>{cells}</tr></table>")
        elif t == "decisions" and d:
            parts.append(f"<h3>{escape(sec['title'])}</h3>")
            for p in d:
                rec = next(o for o in p["options"] if o["label"] == p["recommended"])
                parts.append(f"<p><b>{escape(p['title'])}</b> (decide by {p['decide_by']})<br>"
                             f"Recommended: {escape(rec['description'])}. {escape(rec['impact'])}</p>")
        elif t in ("status_grid", "watermelons"):
            exc = [r for r in d if r["computed"] != "green" or r["watermelon"]]
            if exc:
                rows = "".join(f"<li><b style='color:{colors[r['computed']]}'>{r['computed'].upper()}</b> {escape(r['id'])} {escape(r['name'])}: "
                               f"{escape(r['rationale'][0])}</li>" for r in exc)
                parts.append(f"<h3>{escape(sec['title'])} (exceptions only)</h3><ul>{rows}</ul>")
    if cockpit_url:
        parts.append(f"<p><a href='{escape(cockpit_url)}' style='background:#0f766e;color:#fff;padding:10px 16px;border-radius:8px;text-decoration:none'>Open the live view</a></p>")
    parts.append("<p style='color:#98a1ae;font-size:12px'>Sent by GROUNDTRUTH. This e-mail is a channel, not the record: "
                 "the central store is the single source of truth.</p>")
    return "<div style='font-family:Segoe UI,Arial,sans-serif;color:#14181f;max-width:720px'>" + "".join(parts) + "</div>"


def _text(vm: dict, cockpit_url: str | None) -> str:
    lines = [vm["view"]["title"], vm["program"]["name"], ""]
    for sec in vm["sections"]:
        if sec["type"] == "headline":
            lines += [sec["data"]["text"], ""]
        elif sec["type"] == "kpis":
            lines += [f"- {k['label']}: {k['value']}" for k in sec["data"]] + [""]
    if cockpit_url:
        lines.append(f"Live view: {cockpit_url}")
    return "\n".join(lines)


def render_eml(vm: dict, to: str = "steering-committee@example.com", cockpit_url: str | None = None) -> bytes:
    msg = EmailMessage()
    msg["Subject"] = f"[{vm['program']['id']}] {vm['view']['title']}: as of {vm['program']['as_of']}"
    msg["From"] = "groundtruth@example.com"
    msg["To"] = to
    msg.set_content(_text(vm, cockpit_url))
    msg.add_alternative(_html(vm, cockpit_url), subtype="html")
    return bytes(msg)
