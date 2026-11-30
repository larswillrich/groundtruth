# Adoption: Wingman → Autopilot → Mission Control

No enterprise jumps from status templates to an autonomous PMO overnight. GROUNDTRUTH is introduced in **three stages that build on each other**. Each stage delivers value on its own, and nothing from an earlier stage is thrown away.

```
   WINGMAN  ───────────────▶   AUTOPILOT  ───────────────▶   MISSION CONTROL
   "flies with you"            "flies itself,                "runs the whole
                                pilot supervises"             fleet"

   Weeks                       Months                        Quarters
   No IT project               Light IT project              Transformation programme
   Project                     Programme                     Portfolio
```

The architecture is the same at every stage: **connectors → central store → agents → view templates → channels**. Only the connectors change: file exports at the start, read-only APIs next, read/write APIs last. That is why nothing has to be rebuilt.

---

## ✈️ Stage 1: WINGMAN, relief from day one

> *Sarah gets a colleague who never gets tired.*

**Idea:** zero integration and no new system. Use what already exists.

| | |
|---|---|
| **Input** | Jira exports, finance extracts, meeting transcripts, existing status templates |
| **Runs on** | A laptop or a VM in the client tenant; LLM via the client's enterprise endpoint |
| **Agents** | Meeting agent, status engine, early warning, decision drafts |
| **Channels** | Web cockpit (static), PowerPoint in the client master, e-mail digest |
| **Autonomy** | L1–L2 (summarise, propose) |
| **IT effort** | Practically none: no interfaces, no write access |
| **Time to value** | 2–4 weeks |
| **Commercial model** | Fixed-price package ("Wingman in 30 days", including training) |

**What changes:** Sarah's Wednesday nights get shorter. The chain is still there, but it runs faster. In this repository: `groundtruth demo` *is* Wingman.

**Upsell trigger:** exporting and uploading by hand becomes the bottleneck.

---

## 🛫 Stage 2: AUTOPILOT, status computed from the systems

> *The chain gets shorter. Status no longer comes from the team lead; it comes from Jira.*

**Idea:** agents fetch the data themselves. Status is computed, not written.

| | |
|---|---|
| **Input** | Read-only API/MCP connectors: Jira, Confluence, SharePoint, MS Project, Teams transcripts |
| **Store** | Ground Truth Model in a managed database in the client tenant |
| **Agents** | + Chaser (with approval), Jira hygiene, dependency tracking; event- and schedule-driven |
| **Channels** | Live cockpit, Teams cards, embedded views (JSON API) in the intranet or Confluence |
| **Autonomy** | L2–L3 (propose, act with approval) |
| **IT effort** | Medium: service accounts, security review, hosting in the client tenant |
| **Time to value** | 8–12 weeks |
| **Commercial model** | Implementation project plus a run retainer |

**What changes:** the firewall ticket from the prologue would have shown up on day 2, instead of never.

**Upsell trigger:** several programmes run on Autopilot, and the board wants a portfolio view and scenarios.

---

## 🛰️ Stage 3: MISSION CONTROL, the portfolio nervous system

> *The chain is gone. Everybody looks at the same truth.*

**Idea:** the PMO becomes a data-driven decision engine for the whole portfolio.

| | |
|---|---|
| **Input** | + SAP PPM/CO, ServiceNow SPM, Planview/Clarity, capacity data |
| **Store** | Portfolio knowledge graph across all programmes |
| **Agents** | + Portfolio strategist (scenarios), capacity planner, finance controller, compliance agent, "Ask the portfolio" |
| **Write-back** | Into source systems, within guardrails |
| **Governance** | Agent control centre: monitoring, audit trail, autonomy levels per agent |
| **Autonomy** | L3–L4 (act within guardrails) |
| **IT effort** | High: integration programme and platform operations |
| **Time to value** | 6–12 months (incremental) |
| **Commercial model** | **Managed Agentic PMO Service** (recurring revenue, optionally outcome-based) |

**What changes:** the steering committee no longer argues about *whether* a number is right, only about *what to do*.

---

## Side by side

| | WINGMAN | AUTOPILOT | MISSION CONTROL |
|---|---|---|---|
| **Promise** | "Less drudgery" | "Status without status meetings" | "Decide instead of report" |
| **Telephone game** | gets faster | gets shorter | is replaced |
| **Data access** | Manual export | API, read-only | API, read & write |
| **Scope** | Project | Programme | Portfolio |
| **Autonomy** | L1–L2 | L2–L3 | L3–L4 |
| **IT involvement** | Minimal | Security & integration | Platform partnership |
| **Duration** | 2–4 weeks | 2–3 months | 6–12 months |
| **Commercial model** | Fixed price | Project + retainer | Managed service |

---

## Trust is built in: autonomy levels

| Level | The agent may … | Example |
|---|---|---|
| **L1** | summarise | Meeting minutes |
| **L2** | propose | Status with rationale, decision drafts |
| **L3** | act with approval | Create a Jira ticket, send a reminder |
| **L4** | act within guardrails | Data hygiene, refreshing views |

Further guardrails:

- **Traceability.** Every statement, number and status links to its source (`jira:PHX-4711`, `meeting:…#L10`, `sap-co:CC-7007`).
- **Permissions are inherited** from the source systems.
- **Runs in the client tenant.** The LLM is swappable (Anthropic API, Bedrock, Vertex, Foundry).
- **Works council (Germany, § 87 BetrVG).** GROUNDTRUTH measures *work, not people*. Signals relate to tickets, milestones and budgets, never to individual performance. Plan a works agreement from day one.
- **EU AI Act.** Transparency and human oversight are part of the architecture: humans attest, and agents never set a final status.

## New roles in the PMO

| Today | With GROUNDTRUTH | Focus |
|---|---|---|
| PMO analyst | **Agent operator** | Curates agent output, tunes rules and view templates |
| PMO lead | **Decision architect** | Designs governance, escalation logic, decision formats |
| *(new)* | **Ground truth steward** | Owns the data model and data quality |
| Project lead | **Status owner** instead of status writer | Confirms or challenges the computed status, with a reason |

## Industries where a ground truth is mandatory

| Industry | Typical programmes | Drivers | What GROUNDTRUTH adds |
|---|---|---|---|
| **Banking** | Core banking modernisation, regulatory change | DORA, MaRisk, BAIT | Audit-proof decision history, documented LLM outsourcing |
| **Insurance** | Policy migration, core system renewal | Solvency II, VAIT | Dependency management across migration waves |
| **Pharma** | System roll-outs, plant expansions | GxP, CSV/CSA | Audit trail, validated agent workflows, change control |
| **Manufacturing** | S/4 transformation, plant roll-outs | Multi-site complexity | Roll-out steering across sites, SAP integration |
