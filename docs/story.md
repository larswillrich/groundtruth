# The GROUNDTRUTH Story

*From the telephone game to one shared truth.*

---

## 1. Prologue: Monday, 8:47 a.m.

Sarah is a PMO analyst in a large bank transformation programme. 14 workstreams, 230 people, three delivery partners. The steering committee meets on Thursday.

Her Monday starts like every Monday:

- **8:47 a.m.** Reminder to 14 workstream leads: *"Please fill in the status template by Wednesday noon."*
- **Tuesday.** Three templates are back. Two of them are last quarter's version.
- **Wednesday, 11:30 a.m.** Sarah chases by phone. One lead says: *"Just put green, like last week."*
- **Wednesday, 10:15 p.m.** Sarah builds 38 slides out of Excel numbers, Jira screenshots and e-mails. She does not know what a "blocked interface to the core banking system" means technically. She sets the traffic light to amber because it "sounded kind of critical".
- **Thursday, 2:00 p.m.** The steering committee spends 40 minutes on slide 12. Nobody in the room knows whether the number is right. The decision is postponed.
- **Friday.** A developer in workstream 7 writes in Jira: *"Blocked for 19 days. Without approval of the firewall rule, no go-live in Q2."* That ticket never made it onto a slide.

Sarah is not bad at her job. She is very good at it. **The system she works in is the problem.**

---

## 2. The problem: a programme playing the telephone game

In every large programme, information travels through a chain of people before it reaches those who decide:

```
 Where the work happens                                              Where decisions happen
 ──────────────────────                                              ──────────────────────

 Developer ──▶ Team lead ──▶ Project lead ──▶ Programme ──▶ PMO ──▶ Steering ──▶ Board
                                              lead                    committee

  "Blocked,      "Small          "Slight            "Broadly     "Amber"   "On plan,      "Fine."
   firewall       integration     delay, actions     on plan"               risks
   rule missing,  delay"          initiated"                                addressed"
   19 days"
```

At every hand-over the same thing happens: **information is translated, compressed, coloured and delayed.**

### Five diseases of classic reporting

**① The people who report do not understand the work they report on.**
Most people in the reporting chain are not experts in the work itself. They translate engineering language into management language without fully mastering either. That is not individual failure. Once the work is divided up this way, it cannot be avoided.

**② Everybody knows something different.**
The developer knows the ticket, the project lead the budget, the PMO the dates, the steering committee the strategy. These pieces are never put together. **There is no central, shared state of knowledge.** Every meeting starts with *"Is everyone on the same page?"*, and the honest answer is always no.

**③ Status is an opinion, not a measurement.**
Red, amber or green is set by a human, based on gut feeling, office politics and self-protection. The result is the famous **watermelon status**: green outside, red inside. Nobody wants to be the first to report red.

**④ Information is stale before it arrives.**
From the event in Jira to the slide in the steering committee often takes two to three weeks. Decisions are taken about a past that no longer exists.

**⑤ The PMO becomes a data-courier service.**
The people who should steer spend their week chasing, copying, consolidating and formatting. Little time is left for analysis, risk detection and decision preparation. In programmes supported by strategy firms or the Big Four, this work is billed at four-figure daily rates.

> **The core insight:** the truth about a programme already exists, in Jira tickets, Confluence pages, commits, meetings, SAP postings and e-mails. It just never reaches the people who decide without being distorted on the way.

---

## 3. Why nobody has solved this yet

| Approach | Promise | Why it falls short |
|---|---|---|
| **Better templates** | Uniform reporting | Humans remain data couriers, just with prettier forms. |
| **PPM tools** (Planview, Clarity, ServiceNow SPM) | One platform for everything | Yet another system to maintain by hand. The work happens elsewhere. |
| **Dashboards & BI** | Real-time transparency | Shows numbers, not meaning. Nobody interprets a burndown chart for the board. |
| **More PMO staff** | More capacity | Cost scales linearly, and the chain gets even longer. |
| **"AI features" in single tools** | Summaries at the push of a button | Stay inside their silo. Jira AI does not know SAP; the office copilot does not know the Jira board. |
| **PowerPoint as the record** | Everybody can read it | Every deck is a fork of the truth. By Friday there are five versions, and none of them is right. |

Each time, the root problem stays: **humans carry information from where it is created to where it is needed**, and translate content they do not fully understand along the way.

---

## 4. The turn: agents read the work where it happens

For the first time there is a technology that can do three things at once:

1. **Read** what is in systems and conversations, in the language of the work itself: code, tickets, minutes, postings.
2. **Understand** what it means: a missing firewall rule blocks a go-live, which puts a milestone at risk.
3. **Translate** it for every audience, without loss and with a source reference.

Agents are not one more link in the chain. They **replace the chain** with one shared truth that everybody can read in their own language.

```
 BEFORE: a chain                               AFTER: a star

 A ──▶ B ──▶ C ──▶ D ──▶ E                          Developer
                                                        │
 Every link loses information              PL ─── ┌─────────────┐ ─── Board
                                                  │ GROUNDTRUTH │
                                           PMO ── │ one shared  │ ── Steering
                                                  │   truth     │    committee
                                                  └─────────────┘
                                                        │
                                                   Business
```

### The five principles

| | Before | GROUNDTRUTH |
|---|---|---|
| **1. Computed, not reported** | Status is written into a template | Status is derived from the systems; humans confirm or challenge it, with a reason |
| **2. Continuous, not cyclical** | Weekly reporting rhythm | The picture updates continuously; escalation on deviation |
| **3. Decisions, not documents** | The deck is the deliverable | The decision is the deliverable; the deck is a by-product |
| **4. Truth from systems, judgement from humans** | Humans carry data | Agents carry data; humans assess and decide |
| **5. One truth, many channels** | Every deck, mail and Excel is its own copy of the truth | One central store. PowerPoint, e-mail, Teams and the web cockpit are *channels* that render it, and they never store anything |

Principle 5 matters most for adoption. **Reporting by PowerPoint or e-mail is not the goal.** If a board wants slides, it gets slides, rendered from the central store, with the data date and sources in the footer of every slide. Nobody edits numbers in a deck; you fix the source system and the deck follows.

GROUNDTRUTH replaces no tool. Jira stays Jira, PowerPoint stays PowerPoint, SAP stays SAP. GROUNDTRUTH is the **layer in between** that turns scattered fragments into one shared picture.

---

## 5. Epilogue: Monday, 8:47 a.m., one year later

Sarah opens Teams. The weekly picture is already there:

> **Situation, week 23 · Programme Phoenix**
> 12 of 14 workstreams on track *(confirmed by their status owners)*.
> ⚠️ **WS07:** Q2 go-live at risk. Cause: missing firewall approval, blocked for 3 days ([PHX-4711]). Affects milestone M04 and, through dependency D-17, workstream 9.
> 💡 **Decision for the steering committee:** escalate to the CISO by Wednesday, or re-plan M04 by 3 weeks (cost of delay: EUR 252,000).
> 📎 Deck for Thursday: rendered from the same data, every number with its source.

Sarah spends her Monday on the phone with the CISO's office. On Thursday, the steering committee takes 35 minutes. **A decision is made.**

The developer from workstream 7, by the way, never filled in a status template. He just wrote his ticket, **and it got through.**

> Every sentence of this epilogue is produced by the code in this repository. Run `groundtruth demo` and see for yourself.
