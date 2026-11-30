# GROUNDTRUTH import format

A programme workspace is a folder. Only `program.yaml` is required; every other file adds signals. Run `groundtruth validate .` after every change.

```
workspace/
├── program.yaml            # required: structure
├── jira_export.csv         # work items
├── finance_extract.csv     # budget
├── status_templates.csv    # what humans reported (enables the watermelon check)
├── raid.yaml               # decisions, actions, risks, each with a source
├── transcripts/*.md        # used only if raid.yaml is absent (built-in keyword extraction)
├── raw/                    # original exports + your conversion scripts (not read by the engine)
└── views/*.yaml            # view templates
```

Dates are ISO (`2027-06-07`). IDs are free text but must match across files (`WS07`, `M04`).

## program.yaml

```yaml
program:
  id: PHX                         # short prefix
  name: "Phoenix - Core Banking Modernisation"
  sponsor: "Chief Operating Officer"
  start: 2027-01-04               # programme start (used for schedule-gap maths)
  as_of: 2027-06-07               # reporting date = "today" for the engine
  currency: EUR
  description: "optional"

workstreams:                      # 1..n
  - { id: WS07, name: "Core Banking Integration", lead: "R. Costa", status_owner: "R. Costa" }

milestones:                       # 0..n
  - { id: M04, workstream_id: WS07, name: "API gateway live", due: 2027-06-30, critical: true, done: false }

dependencies:                     # 0..n: workstream_id depends on milestone_id
  - { id: D-17, workstream_id: WS09, milestone_id: M04, description: "Mobile app needs the gateway" }
```

## jira_export.csv

| column | required | values |
|---|---|---|
| `key` | yes | ticket key, e.g. `PHX-4711` |
| `summary` | yes | title |
| `workstream` | yes | a workstream id from program.yaml |
| `milestone` | no | a milestone id, or empty |
| `status` | yes | `todo` \| `in_progress` \| `blocked` \| `done` |
| `story_points` | no | integer, default 1 (used as weight) |
| `blocked_since` | if blocked | ISO date the block started |
| `blocked_reason` | no | short text |
| `waiting_on` | no | who must act (team, role or function, not a named individual where avoidable) |

## finance_extract.csv

| column | meaning |
|---|---|
| `cost_center` | unique id, e.g. `CC-7007` |
| `workstream` | workstream id |
| `budget_total` | total budget |
| `plan_to_date` | planned spend until `as_of` |
| `actual_to_date` | actual spend until `as_of` |
| `monthly_burn` | current monthly run-rate (used for cost-of-delay) |

## status_templates.csv

What the leads wrote into the old status template. GROUNDTRUTH compares it to the computed status.

| column | values |
|---|---|
| `workstream` | workstream id |
| `rag` | `green` \| `amber` \| `red` |
| `comment` | free text |
| `reported_by` | name |
| `reported_on` | ISO date |

## raid.yaml

Written by a person or by the coding agent from transcripts, minutes and e-mails. **Every item needs a `source`**; `validate` rejects items without one.

```yaml
decisions:
  - title: "Keep the mock gateway until the production firewall rule is in place"
    date: 2027-06-03
    made_by: "R. Costa"
    workstream: WS07
    source: { system: meeting, ref: "2027-06-03_ws07-standup.md#L13", excerpt: "decision: we keep the mock gateway ..." }

actions:
  - title: "Chase security team for a change-board slot"
    owner: "R. Costa"
    due: 2027-06-04
    done: false
    workstream: WS07
    source: { system: meeting, ref: "2027-06-03_ws07-standup.md#L11" }

risks:
  - title: "Q2 go-live at risk if CISO sign-off for the firewall rule is delayed"
    severity: high              # low | medium | high
    mitigation: null            # text, or null if none was stated
    owner: "B. Schulz"
    workstream: WS07
    source: { system: meeting, ref: "2027-06-03_ws07-standup.md#L10", excerpt: "If that does not come through soon, the Q2 go-live is at risk." }
```

Extraction rules for agents:
- Extract only what was said. No inferred risks, no paraphrase that changes meaning.
- `ref` = file name + `#L<line>`, so a reader can find it.
- Severity `high` only if the speaker ties it to a go-live, a critical milestone, regulation, or "at risk"; otherwise `medium`.
- Resolve relative due dates ("by Friday") against the meeting date.
- On weekly updates, append. Set `done: true` on finished actions instead of deleting them.

## Status rules (what the engine computes)

| rule | severity |
|---|---|
| Blocked item on a critical milestone due within 30 days | red |
| Blocked item on a critical milestone further out, or any blocker ≥ 10 days | amber |
| Milestone past due and not done | red |
| Schedule gap (time elapsed − scope done) > 25% / > 40% | amber / red |
| Budget actual vs. plan to date > +10% / > +20% | amber / red |
| High risk without mitigation | amber |
| ≥ 3 overdue actions | amber |
| Depends on a milestone that is at risk | amber (early warning) |

A workstream's status is the worst of its signals. A **watermelon** means the reported status is better than the computed one.
