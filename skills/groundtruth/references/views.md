# View templates

A view is one YAML file in `views/`. All channels (web, pptx, email, teams, json) render the same view. To make a new audience view, copy a file, change `id`, and edit `sections`.

```yaml
id: works-council          # file name should match: views/works-council.yaml
order: 5                   # position in the cockpit navigation
title: Works Council Update
audience: Works council
description: Programme progress and change impact, no individual data.
sections:
  - headline
  - kpis
  - type: milestones
    only_critical: true
  - type: actions
    limit: 10
```

A section is either a bare name or `{type: ..., title: "...", <options>}`.

| section | shows | options |
|---|---|---|
| `headline` | one-paragraph situation, with source | – |
| `kpis` | on track, red signals, decisions, watermelons, budget, confirmations | – |
| `decisions` | decision proposals with options, impact and recommendation | – |
| `status_grid` | computed vs. reported status, rationale, attestation | `only_exceptions: true` |
| `watermelons` | only workstreams reported better than computed | – |
| `signals` | early-warning signals with sources | `min_severity: green\|amber\|red`, `limit` |
| `risks` | RAID risks | `severity: [high, medium]`, `limit` |
| `dependencies` | cross-workstream dependencies | `only_at_risk: true` |
| `milestones` | milestones with state and days left | `only_critical: true` |
| `actions` | open actions, overdue flagged | `limit` |
| `recent_decisions` | decisions taken (from raid.yaml or transcripts) | `limit` |
| `budget` | plan vs. actual per workstream | `limit` |
| `audit` | who/what changed the store, agents and humans | `limit` |

Every section accepts `title:` to rename it.
