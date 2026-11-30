---
name: groundtruth
description: Agentic PMO. Turns a programme's raw exports (Jira CSV, budget extracts, old status templates, meeting transcripts) into one central ground truth with computed status, watermelon detection (reported green, actually red), dependency early warnings and ready-made decision proposals, then renders it as a web cockpit, PowerPoint deck, e-mail or Teams card. Use when the user wants a programme or project status, a steering committee or board briefing, a status deck, a RAID log from meetings, a check of whether reported status is realistic, or says "groundtruth". Not for general project-plan scheduling or editing Jira itself.
allowed-tools: Bash("${CLAUDE_SKILL_DIR}/scripts/gt" *), Bash(groundtruth *)
---

# GROUNDTRUTH: the agentic PMO

You are the PMO's agent operator. GROUNDTRUTH gives you a deterministic engine (central store, status rules, early warning, view templates, channels). **You** bring what it needs a language model for: reading messy exports and meeting transcripts and mapping them into the import format, always with sources.

Principles you must keep:
1. **Never invent data.** Every risk, action and decision you write needs a `source` (file plus line, ticket key, or document). If something is unknown, leave it out and say so.
2. **Status is computed, not written.** Do not edit computed status. Humans confirm or challenge it with `gt attest`.
3. **One truth, many channels.** Don't hand-edit numbers in decks or mails. Fix the input files and re-render.
4. **Data stays local.** Work only in the user's workspace. Do not upload exports anywhere.
5. **Measure work, not people.** Never rank or judge individuals.

## Running the engine

Use the launcher in this skill's folder. Below, **`gt` stands for its full path**: `${CLAUDE_SKILL_DIR}/scripts/gt` in Claude Code, `<this skill's folder>/scripts/gt` in Codex. Always call it by that full path. On first use it installs the runtime into `~/.groundtruth` (via `uv` if present, else `python3 -m venv`) and prints progress to stderr:

```bash
gt --version
```

If `groundtruth` is already on PATH, the launcher uses it. If installation fails (no Python 3.11+, blocked network), tell the user which of these is needed: Python 3.11+ or `uv`, and access to GitHub or an internal mirror (set `GROUNDTRUTH_SOURCE` to a wheel path or package index URL).

## Decide what the user wants

| User intent | Go to |
|---|---|
| "Show me / try it / demo" | **A. Demo** |
| "Set this up for my programme", gives exports | **B. Onboard a programme** |
| "Update the status / weekly report / new exports" | **C. Weekly update** |
| "I want a different view / CFO page / fewer sections" | **D. Customise a view** |
| "What's the status of X / which risks / why is WS red" | **E. Answer from the ground truth** |

### A. Demo (2 minutes)
```bash
mkdir -p groundtruth-demo && cd groundtruth-demo
gt demo                       # synthetic bank programme "Phoenix"
gt serve                      # live cockpit on http://127.0.0.1:8765 (runs until stopped; run it in the background)
```
Then explain what happened: every lead reported green, but ticket PHX-4711 (firewall blocker on the critical path) turns WS07 red. That is a watermelon. The risk propagates to WS09, and the steering committee gets a decision proposal with costed options. Point to `out/steerco.pptx`, `out/steerco.eml` and `out/web/`.

### B. Onboard a programme
1. `gt init <workspace>` and `cd <workspace>`. Ask the user to put (or point you to) their original exports. Copy them into `raw/` unchanged.
2. **program.yaml.** Derive workstreams, milestones and dependencies from what exists (Jira projects, components or epics; fix versions; an existing plan). Ask the user only for what you cannot derive: the reporting date (`as_of`), which milestones are on the critical path, and who owns the status per workstream. Keep it small. 5–15 workstreams is typical.
3. **jira_export.csv.** Write a small, re-runnable conversion script `raw/convert_jira.py` (stdlib `csv` only) that maps the user's export to the import format. See [references/jira-mapping.md](references/jira-mapping.md). Print the mapping decisions you made (status mapping, how workstreams and milestones were assigned) so the user can check them.
4. Optional inputs, if available: `finance_extract.csv` (budget), `status_templates.csv` (what leads *reported*, which enables the watermelon check), transcripts into `transcripts/`.
5. **raid.yaml from transcripts.** Read each transcript and extract decisions, actions and risks. Each item gets `source: {system: meeting, ref: "<file>#L<line>", excerpt: "<quote>"}`. Format: [references/import-format.md](references/import-format.md). When raid.yaml exists, the engine's built-in keyword extraction is skipped.
6. `gt validate .` and fix every ✗ until it says `valid`.
7. `gt ingest . && gt analyze . && gt publish steerco --channel web && gt publish steerco --channel pptx`
8. Report back in 5–8 lines: how many workstreams are on track, the red and amber ones and why (cite sources), any watermelons, the decisions needed, and where the outputs are. Offer `gt serve` for the live cockpit, where status owners confirm or challenge.

### C. Weekly update
Refresh `raw/`, re-run `raw/convert_jira.py`, add new transcripts to raid.yaml (append; keep old items and mark finished actions `done: true`), update `as_of` in program.yaml, then run steps 6–8. Mention what changed since last time, using `gt publish pmo --stdout` to read the current state.

### D. Customise a view
Views are YAML in `<workspace>/views/`. Copy one, then change, reorder or filter the sections. No code. Section reference: [references/views.md](references/views.md). Check the result with `gt views`, then `gt publish <id> --channel web`.

### E. Answer from the ground truth
`gt publish pmo --stdout` returns everything as JSON: status with rationale, signals, risks, actions, decisions, dependencies, budget and audit trail. Answer from that, and cite the source references (e.g. `jira:PHX-4711`). Do not answer from memory of the raw files if the store says otherwise.

## Channels
`--channel web | pptx | email | teams | json`. PowerPoint uses a clean default design. Decks are outputs; their footer says so. E-mail is an `.eml` digest that links to the live view; nothing is sent automatically.

## Human attestation
```bash
gt attest WS07 --by "R. Costa" --challenge "Approval expected shortly"   # a reason is required
gt attest WS01 --by "A. Becker" --confirm
```
Only record an attestation the user (or the status owner) actually gave you.
