<div align="center">

# GROUNDTRUTH

### The agentic PMO. One shared truth instead of the telephone game.

**Status is computed, not reported. Decisions, not decks. One truth, many channels.**

[Install](#install-in-one-line) · [The story](docs/story.md) · [How it works](#how-it-works) · [Adoption path](docs/adoption.md) · [Roadmap](#roadmap)

![Python](https://img.shields.io/badge/python-3.11%2B-0f766e)
![Tests](https://img.shields.io/badge/tests-16%20passing-15803d)
![Claude Code](https://img.shields.io/badge/Claude%20Code-plugin-d97757)
![Codex](https://img.shields.io/badge/Codex-skill-14181f)
![Status](https://img.shields.io/badge/stage-Wingman%20MVP-b45309)
![Data](https://img.shields.io/badge/demo%20data-100%25%20synthetic-5b6472)

<img src="docs/img/steerco.png" alt="GROUNDTRUTH steering committee view" width="900">

</div>

---

## Install in one line

GROUNDTRUTH is an **agent skill**. Your coding agent (Claude Code or Codex) is the interface and brings the language model. GROUNDTRUTH brings the PMO engine. No API key, no server, no IT project.

**Claude Code**
```bash
claude plugin install groundtruth --marketplace larswillrich/groundtruth
```

**Codex** (or Claude Code without plugins)
```bash
curl -fsSL https://raw.githubusercontent.com/larswillrich/groundtruth/main/install.sh | sh
```

Then just say:

> *"Run the GROUNDTRUTH demo"*: a synthetic bank programme, end to end, in two minutes.
> *"Set up GROUNDTRUTH for my programme"*: hand over your Jira export, transcripts and status templates; the agent maps them, validates them and renders the steering committee view.

The runtime installs itself on first use (via `uv` or Python 3.11+). Org-wide roll-out, restricted networks and pinning: **[docs/install.md](docs/install.md)**.

---

## The 38-slide problem

Monday, 8:47 a.m. Sarah, a PMO analyst in a bank's core banking programme, sends her weekly reminder to 14 workstream leads: *"Please fill in the status template by Wednesday."*

By Wednesday night she has built 38 slides out of Excel, Jira screenshots and e-mails. She does not know what a "blocked interface to the core banking system" means technically. She sets it to amber because it "sounded critical". On Thursday the steering committee spends 40 minutes on slide 12. Nobody knows whether the number is right. The decision is postponed.

On Friday a developer writes in Jira: ***"Blocked for 19 days. No firewall approval, no go-live in Q2."*** That ticket never made it onto a slide.

**Sarah is not the problem. The chain is.**

```mermaid
flowchart LR
    D["👩‍💻 Developer<br/><i>'Blocked 19 days,<br/>firewall rule missing'</i>"] --> T["Team lead<br/><i>'Small integration<br/>delay'</i>"]
    T --> P["Project lead<br/><i>'Slight delay,<br/>actions initiated'</i>"]
    P --> PMO["PMO<br/><i>'Amber'</i>"]
    PMO --> S["Steering committee<br/><i>'On plan,<br/>risks addressed'</i>"]
    S --> B["Board<br/><i>'Fine.'</i>"]
    style D fill:#fdecec,stroke:#b91c1c
    style B fill:#e8f5ec,stroke:#15803d
```

Every hand-over **translates, compresses, colours and delays**. The people reporting do not understand the work they report on. Everybody knows a different fragment, and there is no central state of knowledge. Status is an opinion (the infamous *watermelon*: green outside, red inside). And the PMO, the people who should steer, spend their week as data couriers.

> The truth about a programme already exists: in Jira, Confluence, SAP, meetings and e-mails. It just never reaches the people who decide without being distorted on the way.

📖 **[Read the full story →](docs/story.md)**

---

## The turn: from a chain to a star

GROUNDTRUTH replaces the chain with **one central ground truth**. Agents read the work where it happens, derive status and risks with traceable rules, and prepare decisions. Humans do what only humans can do: judge, confirm or challenge, and decide.

```mermaid
flowchart LR
    subgraph SOR["Where the work happens"]
        J[Jira / Confluence]
        SAP[SAP CO / PPM]
        M[Meetings / Teams]
        PL[Programme plan]
    end
    subgraph GT["GROUNDTRUTH"]
        C[Connectors] --> STORE[("Central store<br/>Ground Truth Model<br/>+ audit trail")]
        STORE <--> A["Agents<br/>meeting · status engine<br/>early warning"]
        STORE --> V["View templates<br/>steerco · board · pmo · cfo · yours"]
    end
    subgraph CH["Channels: render, never store"]
        W[Web cockpit]
        PP[PowerPoint]
        E[E-mail]
        TM[Teams]
        API[JSON API]
    end
    J & SAP & M & PL --> C
    V --> W & PP & E & TM & API
    H(["👤 Status owners<br/>confirm / challenge"]) -.-> STORE
```

### Five principles

| | Before | GROUNDTRUTH |
|---|---|---|
| **1 · Computed, not reported** | Status is typed into a template | Status is derived from the systems; owners confirm or challenge it, with a reason |
| **2 · Continuous, not cyclical** | Weekly reporting rhythm | The picture updates continuously; escalation on deviation |
| **3 · Decisions, not documents** | The deck is the deliverable | The decision is the deliverable; the deck is a by-product |
| **4 · Systems for truth, humans for judgement** | Humans carry data | Agents carry data; humans assess and decide |
| **5 · One truth, many channels** | Every deck and mail is its own fork of the truth | **One store.** PowerPoint, e-mail and Teams are *channels* that render it, and they never store anything |

---

## How it works

### 1 · One central store, with sources on everything

The [Ground Truth Model](src/groundtruth/model.py) is the canonical PMO data model: `Program`, `Workstream`, `Milestone`, `Dependency`, `WorkItem`, `BudgetLine`, `Risk`, `Decision`, `Action`, plus what agents compute: `Signal`, `StatusAssessment`, `DecisionProposal`. Every entity carries `sources`, so **no number exists without a reference** (`jira:PHX-4711`, `meeting:2027-06-03_ws07-standup.md#L10`, `sap-co:CC-7007`). Every write, whether by a connector, an agent or a human, lands in an append-only audit trail.

### 2 · Agents that do the PMO's homework

| Agent | What it does |
|---|---|
| **[Meeting agent](src/groundtruth/agents/meeting.py)** | Turns transcripts into decisions, actions and risks, each linked to the exact line it came from. Deterministic offline; `--llm` uses Claude for extraction. |
| **[Status engine](src/groundtruth/agents/status.py)** | Computes status per workstream from transparent, tunable rules: critical-path blockers, schedule gap, overdue milestones, budget variance, unmitigated risks, overdue actions. Flags **watermelons**: reported green, computed red. |
| **[Early warning](src/groundtruth/agents/early_warning.py)** | Propagates risk along dependencies (WS07 slips, so WS09 gets warned) and drafts **decision proposals** with options and quantified cost of delay. |

### 3 · View templates: you don't need to know what the client wants

Nobody knows up front what a given steering committee, CFO or works council wants to see. So views are **declarative YAML**, not hard-coded screens. Copy one, reorder sections, filter, done. No code change.

```yaml
# views/steerco.yaml
id: steerco
title: Steering Committee Briefing
sections:
  - headline
  - kpis
  - decisions
  - type: status_grid
    only_exceptions: true
  - type: signals
    min_severity: amber
  - type: dependencies
    only_at_risk: true
```

Available sections: `headline` `kpis` `decisions` `status_grid` `watermelons` `signals` `risks` `dependencies` `milestones` `actions` `recent_decisions` `budget` `audit`. The repo ships with four templates: **steerco**, **board**, **pmo** and **cfo**.

### 4 · Channels: PowerPoint is an output, not the record

The same view renders to every channel. Change the data, and every channel changes with it.

<table>
<tr>
<td width="50%"><b>Web cockpit</b>: live; owners confirm or challenge in place<br><img src="docs/img/pmo.png" alt="PMO cockpit"></td>
<td width="50%"><b>PowerPoint</b>: same view, client master, sources in the footer<br><img src="docs/img/deck-decision.png" alt="Decision slide rendered to PowerPoint"></td>
</tr>
</table>

| Channel | Output | Role |
|---|---|---|
| `web` | Live cockpit or static HTML | The reference UI. Embed anywhere via the JSON API. |
| `pptx` | `.pptx`, optionally in the client master (`template=`) | For boards that live in PowerPoint. Footer: *"do not edit numbers here"*. |
| `email` | `.eml` digest | A notification with headline, numbers and decisions that links back to the live view. |
| `teams` | Adaptive Card JSON | Post to a channel via webhook or bot. |
| `json` | View model | For portals, BI tools, Confluence macros and other agents. |

---

## Run it without an agent

Prefer the terminal? The engine is a normal CLI:

```bash
pip install "git+https://github.com/larswillrich/groundtruth"
groundtruth demo          # ingest → agents → owners react → all five channels
groundtruth serve         # live cockpit on http://127.0.0.1:8765
```

```text
① Ingest    {'program-plan': 32, 'jira': 87, 'sap-co': 14, 'status-templates': 14}
② Agents    {'meeting': {'decisions': 2, 'actions': 3, 'risks': 2}, 'status': {'green': 12, 'amber': 1, 'red': 1},
             'watermelons': ['WS07', 'WS09'], 'decision_proposals': 1}
③ Owners    12 confirmed, WS07 challenged (simulated)
④ Channel   web    all views  -> out/web/steerco.html
④ Channel   pptx   steerco    -> out/steerco.pptx
④ Channel   email  steerco    -> out/steerco.eml
④ Channel   teams  steerco    -> out/steerco.teams.json
④ Channel   json   steerco    -> out/steerco.json
```

**What you will see:** programme *Phoenix* (synthetic) has 14 workstreams, and every lead reported **green**. GROUNDTRUTH finds ticket `PHX-4711`, a firewall rule blocked for 3 days that is waiting on the CISO office and sits on the critical path to the Q2 go-live. WS07 turns **red** and is flagged as a 🍉 watermelon. The risk propagates via dependency `D-17` to WS09. The steering committee gets a ready-made decision: *escalate by Wednesday* (recommended) or *re-plan by 3 weeks at EUR 252,000 cost of delay*. A young blocker in WS04, with its milestone 100 days away, deliberately raises **no** alarm.

More commands:

```bash
groundtruth init my-programme                        # scaffold a workspace for a real programme
groundtruth validate my-programme                    # check files against the import format
groundtruth views                                    # list view templates
groundtruth publish board --channel pptx             # any view, any channel
groundtruth attest WS07 --by "R. Costa" --challenge "Approval expected shortly"
groundtruth analyze demo/phoenix --llm               # Claude-based meeting extraction (needs ANTHROPIC_API_KEY)
groundtruth schema                                   # export the Ground Truth Model as JSON Schema
pytest                                               # the story as executable tests
```

Import format (what the agent produces from your exports): **[skills/groundtruth/references/import-format.md](skills/groundtruth/references/import-format.md)**

---

## Adoption: Wingman → Autopilot → Mission Control

The architecture never changes. Only the connectors get deeper.

| | ✈️ **WINGMAN** | 🛫 **AUTOPILOT** | 🛰️ **MISSION CONTROL** |
|---|---|---|---|
| **Promise** | Less drudgery | Status without status meetings | Decide instead of report |
| **Telephone game** | gets faster | gets shorter | is replaced |
| **Connectors** | File exports | Read-only APIs / MCP | Read & write, portfolio-wide |
| **Autonomy** | L1–L2 | L2–L3 | L3–L4 |
| **IT effort** | none | light | platform |
| **Time to value** | 2–4 weeks | 2–3 months | 6–12 months |
| **This repo** | ✅ **today**, as a skill | next | vision |

📈 **[Full adoption model, governance, roles and industries →](docs/adoption.md)**

---

## Built for regulated enterprises

- **Traceable by design.** Every status, number and decision draft links to its source; every change is in the audit trail.
- **Humans stay accountable.** Agents compute and propose; status owners confirm or challenge. A challenge requires a reason.
- **Measures work, not people.** Signals concern tickets, milestones and budgets, never individuals. That makes it possible to agree with a works council.
- **Runs in your tenant.** SQLite today, Postgres or a graph database tomorrow. The LLM is optional and swappable (Anthropic API, Bedrock, Vertex, Foundry).
- **Deterministic core.** The status engine is plain rules that you can read, test and tune in governance. The LLM is used only where language has to be understood.

---

## Repository layout

```
groundtruth/
├── skills/groundtruth/     # the agent skill: SKILL.md, launcher, import format, Jira mapping, view reference
├── .claude-plugin/         # Claude Code plugin + marketplace manifests
├── install.sh              # one-line installer for Claude Code and Codex
├── src/groundtruth/
│   ├── model.py            # Ground Truth Model (pydantic)
│   ├── store.py            # central store + append-only audit trail
│   ├── connectors.py       # files → model, validation (exports today, APIs next)
│   ├── agents/             # meeting · status engine · early warning
│   ├── views.py            # view templates → channel-neutral view model
│   ├── channels/           # web · pptx · email · teams (+ json)
│   ├── pipeline.py         # orchestration, attestation
│   └── cli.py
├── views/                  # steerco.yaml · board.yaml · pmo.yaml · cfo.yaml
├── demo/phoenix/           # synthetic programme: plan, Jira, SAP, transcripts, old templates
├── tests/                  # the Phoenix story + the install path as executable tests
└── docs/                   # story · adoption model · install guide · screenshots
```

## Roadmap

- [x] Ground Truth Model with source references and audit trail
- [x] Meeting agent, status engine, early warning, decision proposals
- [x] Declarative view templates, rendered to web, PowerPoint, e-mail, Teams and JSON
- [x] Synthetic Phoenix demo and story-driven tests
- [x] One-line install as Claude Code plugin and Codex/Claude skill; the host agent does the language work (no API key)
- [ ] Read-only connectors: Jira Cloud, Confluence, MS Graph (Teams transcripts), via MCP
- [ ] LLM narrative per audience ("explain WS07 to the CFO"), always grounded in the store with citations
- [ ] Chaser agent with approval flow (L3)
- [ ] Postgres store, multi-programme portfolio, permission inheritance
- [ ] Rendering into client PowerPoint masters with layout mapping
- [ ] Governance pack: autonomy-level policy, works-agreement template, AI Act checklist

---

<div align="center">

**GROUNDTRUTH**: the truth is in the work. We make sure it arrives.

<sub>All people, numbers and tickets in <code>demo/</code> are fictitious.</sub>

</div>
