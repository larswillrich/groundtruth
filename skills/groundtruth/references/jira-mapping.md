# Mapping a real Jira export

Jira CSV exports (Filters → Export → CSV, all fields) differ per instance. Write `raw/convert_jira.py` once (stdlib `csv` only), print the decisions you made, and rerun it every week.

## Typical source columns

| Jira column (varies) | → import column |
|---|---|
| `Issue key` | `key` |
| `Summary` | `summary` |
| `Status` | `status` (see below) |
| `Custom field (Story Points)` / `Custom field (Story point estimate)` | `story_points` (empty → 1) |
| `Project key`, `Component/s`, `Labels`, `Parent` / `Epic Link` / `Parent summary` | `workstream` (pick ONE rule, confirm with the user) |
| `Fix Version/s`, `Parent` (epic), `Sprint` | `milestone` (pick ONE rule, confirm with the user) |
| `Custom field (Flagged)` = `Impediment` | forces `status = blocked` |
| `Status Category Changed`, else `Updated` | `blocked_since` when blocked (say it's an approximation) |
| `Custom field (Blocked reason)` / last comment | `blocked_reason` |
| `Linked Issues` "is blocked by" → the blocking team or project | `waiting_on` |

Columns that appear several times (e.g. `Labels`, `Fix Version/s`, `Sprint`) come as repeated headers. Read rows with `csv.reader` and collect all indexes for that header name.

## Status mapping (default; adjust to the instance's workflow)

| Jira status (examples) | import |
|---|---|
| To Do, Open, Backlog, Selected for Development, New | `todo` |
| In Progress, In Review, Code Review, Testing, QA, Ready for Release | `in_progress` |
| Blocked, Impeded, On Hold, Waiting (or Flagged = Impediment) | `blocked` |
| Done, Closed, Resolved, Released, Cancelled* | `done` |

\* Cancelled items: drop them rather than count them as done, and say so.

## Checklist before `validate`
- Every `workstream` value exists in program.yaml (create workstreams first, then map).
- Unmapped tickets: report how many and why; don't silently drop them.
- Personal names: keep assignee names out of `waiting_on` where a team or role works. GROUNDTRUTH measures work, not people.
- Keep the original export untouched in `raw/`.
