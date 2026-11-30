"""Microsoft Teams channel - an Adaptive Card for a channel post or chat.

Post it via an incoming webhook or a bot; the card links back to the live view.
"""

from __future__ import annotations

_COLOR = {"green": "Good", "amber": "Warning", "red": "Attention", "neutral": "Default"}


def render_card(vm: dict, cockpit_url: str | None = None) -> dict:
    body: list[dict] = [
        {"type": "TextBlock", "text": vm["view"]["title"], "weight": "Bolder", "size": "Large"},
        {"type": "TextBlock", "text": f"{vm['program']['name']} · as of {vm['program']['as_of']}",
         "isSubtle": True, "spacing": "None"},
    ]
    for sec in vm["sections"]:
        d = sec["data"]
        if sec["type"] == "headline":
            body.append({"type": "TextBlock", "text": d["text"], "wrap": True})
        elif sec["type"] == "kpis":
            body.append({"type": "ColumnSet", "columns": [
                {"type": "Column", "items": [
                    {"type": "TextBlock", "text": k["value"], "size": "ExtraLarge", "weight": "Bolder",
                     "color": _COLOR.get(k["tone"], "Default")},
                    {"type": "TextBlock", "text": k["label"], "isSubtle": True, "wrap": True, "spacing": "None"}]}
                for k in d[:4]]})
        elif sec["type"] == "decisions":
            for p in d:
                rec = next(o for o in p["options"] if o["label"] == p["recommended"])
                body.append({"type": "Container", "style": "warning", "items": [
                    {"type": "TextBlock", "text": f"Decision needed by {p['decide_by']}", "weight": "Bolder"},
                    {"type": "TextBlock", "text": p["title"], "wrap": True},
                    {"type": "TextBlock", "text": f"Recommended: {rec['description']}", "wrap": True, "isSubtle": True}]})
    card = {"type": "AdaptiveCard", "$schema": "http://adaptivecards.io/schemas/adaptive-card.json",
            "version": "1.5", "body": body}
    if cockpit_url:
        card["actions"] = [{"type": "Action.OpenUrl", "title": "Open live view", "url": cockpit_url}]
    return card
