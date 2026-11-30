# GROUNDTRUTH

### Vom Stille-Post-Reporting zur gemeinsamen Wahrheit: das Agentic PMO für Enterprise-Programme

> *„Der Status ist kein Bericht. Der Status ist eine Eigenschaft der Arbeit selbst. Man muss ihn nur lesen können.“*

---

## Inhalt

1. [Prolog: Montag, 8:47 Uhr](#1-prolog-montag-847-uhr)
2. [Das Problem: Ein Programm spielt Stille Post](#2-das-problem-ein-programm-spielt-stille-post)
3. [Warum das bisher niemand gelöst hat](#3-warum-das-bisher-niemand-gelöst-hat)
4. [Die Wende: Agenten lesen die Arbeit dort, wo sie passiert](#4-die-wende-agenten-lesen-die-arbeit-dort-wo-sie-passiert)
5. [Die Architektur der Wahrheit](#5-die-architektur-der-wahrheit)
6. [Die Reise: Wingman → Autopilot → Mission Control](#6-die-reise-wingman--autopilot--mission-control)
7. [Vertrauen ist eingebaut: Governance & Autonomie-Level](#7-vertrauen-ist-eingebaut-governance--autonomie-level)
8. [Die Menschen im neuen PMO](#8-die-menschen-im-neuen-pmo)
9. [Branchen: Wo Ground Truth Pflicht ist](#9-branchen-wo-ground-truth-pflicht-ist)
10. [Epilog: Montag, 8:47 Uhr, ein Jahr später](#10-epilog-montag-847-uhr-ein-jahr-später)
11. [Status dieses Repositories](#11-status-dieses-repositories)

---

## 1. Prolog: Montag, 8:47 Uhr

Sarah ist PMO-Analystin in einem großen Transformationsprogramm einer Bank. 14 Workstreams, 230 Menschen, drei Dienstleister. Am Donnerstag tagt der Lenkungsausschuss.

Ihr Montag beginnt wie jeder Montag:

- **8:47 Uhr:** Erinnerungsmail an 14 Workstream-Leads: *„Bitte bis Mittwoch 12 Uhr Status-Template befüllen.“*
- **Dienstag:** Drei Templates sind da. Zwei davon in der Version vom letzten Quartal.
- **Mittwoch, 11:30 Uhr:** Sarah telefoniert hinterher. Ein Lead sagt: *„Schreib einfach Grün, wie letzte Woche.“*
- **Mittwoch, 22:15 Uhr:** Sarah baut 38 Folien. Sie kopiert Zahlen aus Excel, Jira-Screenshots und E-Mails. Sie versteht nicht, was eine „blockierte Schnittstelle zum Kernbankensystem“ technisch bedeutet. Aber sie macht die Ampel gelb, weil es „irgendwie kritisch klang“.
- **Donnerstag, 14:00 Uhr:** Der Lenkungsausschuss diskutiert 40 Minuten über Folie 12. Niemand im Raum weiß, ob die Zahl stimmt. Die Entscheidung wird vertagt.
- **Freitag:** Ein Entwickler im Workstream 7 schreibt in Jira: *„Blocker seit 19 Tagen. Ohne Freigabe der Firewall-Regel kein Go-Live im Q2.“* Dieses Ticket hat nie eine Folie erreicht.

Sarah ist nicht schlecht in ihrem Job. Sie ist sehr gut darin. **Das System, in dem sie arbeitet, ist das Problem.**

---

## 2. Das Problem: Ein Programm spielt Stille Post

In jedem großen Programm wandert Information durch eine Kette von Menschen, bis sie bei denen ankommt, die entscheiden:

```
 Wo die Arbeit passiert                                         Wo entschieden wird
 ─────────────────────                                         ───────────────────

 Entwickler ──▶ Team Lead ──▶ Projektleiter ──▶ Programm ──▶ PMO ──▶ Lenkungs- ──▶ Vorstand
 Fachexperte                                    leitung              ausschuss

  "Blocker,       "Kleine         "Leichte          "Im          "Gelb"     "Im Plan,    "Läuft."
   Firewall-       Verzögerung     Verzögerung,      Wesentlichen            Risiken
   Regel fehlt,    bei der         Maßnahmen         im Plan"                adressiert"
   19 Tage"        Integration"    eingeleitet"
```

Bei jeder Übergabe passiert dasselbe: **Information wird übersetzt, verdichtet, eingefärbt und verzögert.**

### Die fünf Krankheiten des klassischen Reportings

**① Die Berichtenden verstehen die Arbeit nicht, über die sie berichten.**
Die meisten Menschen in der Reporting-Kette sind keine Experten für die Arbeit selbst. Sie übersetzen Fachsprache in Managementsprache, ohne beide vollständig zu beherrschen. Das ist kein individuelles Versagen. Bei dieser Arbeitsteilung ist es unvermeidlich.

**② Jeder hat einen anderen Wissensstand.**
Der Entwickler kennt das Ticket, die Projektleiterin das Budget, das PMO die Termine, der Lenkungsausschuss die Strategie. Diese Bruchstücke werden nie zusammengesetzt. **Es gibt keinen zentralen, gemeinsamen Wissensstand.** Jedes Meeting beginnt mit der Frage: *„Haben alle denselben Stand?“*, und die ehrliche Antwort ist immer Nein.

**③ Der Status ist eine Meinung, keine Messung.**
Rot, Gelb oder Grün setzt ein Mensch nach Bauchgefühl, Mikropolitik und Selbstschutz. Daraus entsteht der berühmte **Wassermelonen-Status**: außen grün, innen rot. Niemand will der Erste sein, der Rot meldet.

**④ Die Information ist alt, bevor sie ankommt.**
Vom Ereignis in Jira bis zur Folie im Lenkungsausschuss vergehen oft zwei bis drei Wochen. Entschieden wird über eine Vergangenheit, die es so nicht mehr gibt.

**⑤ Das PMO wird zum Datentransport-Unternehmen.**
Die Menschen, die eigentlich steuern sollten, verbringen ihre Woche mit Nachfassen, Kopieren, Konsolidieren und Formatieren. Für Analyse, Risikoerkennung und Entscheidungsvorbereitung bleibt kaum Zeit. In Programmen, die von Strategieberatungen oder Big-Four-Häusern begleitet werden, kostet diese Arbeit Tagessätze im vierstelligen Bereich.

> **Die Kernerkenntnis:** Die Wahrheit über ein Programm existiert bereits: in Jira-Tickets, Confluence-Seiten, Commits, Meeting-Gesprächen, SAP-Buchungen und E-Mails. Sie erreicht nur nie unverfälscht die Menschen, die entscheiden.

---

## 3. Warum das bisher niemand gelöst hat

Versucht wurde es oft:

| Ansatz | Versprechen | Warum es nicht reicht |
|---|---|---|
| **Bessere Templates** | Einheitliches Reporting | Der Mensch bleibt Datentransporteur. Das Template ist nur hübscher. |
| **PPM-Tools** (Planview, Clarity, ServiceNow SPM) | Eine Plattform für alles | Noch ein System, das manuell gepflegt werden muss. Die Arbeit passiert woanders. |
| **Dashboards & BI** | Echtzeit-Transparenz | Zeigen Zahlen, aber keine Bedeutung. Niemand interpretiert einen Burndown-Chart für den Vorstand. |
| **Mehr PMO-Personal** | Mehr Kapazität | Skaliert linear in den Kosten und verlängert die Stille-Post-Kette noch. |
| **„KI-Features“ in einzelnen Tools** | Zusammenfassungen auf Knopfdruck | Bleiben im Silo. Jira-KI kennt kein SAP, Copilot kennt kein Jira-Board. |

Das Grundproblem bleibt jedes Mal bestehen: **Menschen müssen Information von dort, wo sie entsteht, dorthin tragen, wo sie gebraucht wird.** Und sie müssen dabei Inhalte übersetzen, die sie nicht vollständig verstehen.

---

## 4. Die Wende: Agenten lesen die Arbeit dort, wo sie passiert

Zum ersten Mal gibt es eine Technologie, die drei Dinge gleichzeitig kann:

1. **Lesen**, was in Systemen und Gesprächen steht, und zwar in Fachsprache: Code, Tickets, Protokolle, Buchungen.
2. **Verstehen**, was es bedeutet: Eine fehlende Firewall-Regel blockiert einen Go-Live und damit einen Meilenstein.
3. **Übersetzen** für jedes Publikum, ohne Informationsverlust und mit Quellenangabe.

KI-Agenten sind keine weitere Stufe in der Stille-Post-Kette. Sie **ersetzen die Kette** durch eine gemeinsame Wahrheit, die jeder in seiner Sprache abrufen kann.

```
 VORHER: Kette                              NACHHER: Stern

 A ──▶ B ──▶ C ──▶ D ──▶ E                         Entwickler
                                                       │
 Jede Stufe verliert Information          PL ─── ┌─────────────┐ ─── Vorstand
                                                 │ GROUNDTRUTH │
                                          PMO ── │  gemeinsame │ ── Lenkungs-
                                                 │  Wahrheit   │    ausschuss
                                                 └─────────────┘
                                                       │
                                                  Fachbereich

                                          Jeder sieht dieselbe Wahrheit:
                                          in seiner Sprache, auf seiner Flughöhe
```

### Die vier Grundsätze von GROUNDTRUTH

| | Bisher | GROUNDTRUTH |
|---|---|---|
| **1. Berechnet statt berichtet** | Der Status wird in ein Template geschrieben | Der Status wird aus den Systemen abgeleitet; Menschen bestätigen oder widersprechen mit Begründung |
| **2. Kontinuierlich statt zyklisch** | Wöchentlicher Reporting-Rhythmus | Laufende Lagebild-Aktualisierung, Eskalation bei Abweichung |
| **3. Entscheidungen statt Dokumente** | Das Deck ist das Ergebnis | Die Entscheidung ist das Ergebnis; das Deck entsteht nebenbei |
| **4. Wahrheit von Systemen, Urteil von Menschen** | Menschen transportieren Daten | Agenten transportieren, Menschen bewerten und entscheiden |

**Wichtig:** GROUNDTRUTH ersetzt kein Tool. Jira bleibt Jira, PowerPoint bleibt PowerPoint, SAP bleibt SAP. GROUNDTRUTH ist die **Schicht dazwischen**, die aus verstreuten Fragmenten ein gemeinsames Lagebild macht.

---

## 5. Die Architektur der Wahrheit

```
┌──────────────────────────────────────────────────────────────────────┐
│ 5  EXPERIENCE     Teams · Outlook · PowerPoint · Jira-Kommentare     │ ◀ Kein neues Tool.
│                   "Ask the Program" in natürlicher Sprache           │   Dort, wo Menschen
├──────────────────────────────────────────────────────────────────────┤   schon arbeiten.
│ 4  GOVERNANCE     Autonomie-Level · Freigaben · Audit Trail ·        │
│                   Berechtigungen aus den Quellsystemen               │
├──────────────────────────────────────────────────────────────────────┤
│ 3  AGENTEN        Meeting · Status · Deck · Early Warning · RAID ·   │
│                   Dependency · Chaser · Finance · Compliance         │
├──────────────────────────────────────────────────────────────────────┤
│ 2  GROUND TRUTH   Kanonisches PMO-Datenmodell / Knowledge Graph      │ ◀ Das Herzstück:
│    MODEL          Initiative · Milestone · Deliverable · Risk ·      │   der zentrale
│                   Issue · Decision · Dependency · Action · Budget    │   Wissensstand
├──────────────────────────────────────────────────────────────────────┤
│ 1  SYSTEMS OF     Jira · Confluence · MS Project · SAP PPM/CO ·      │
│    RECORD         ServiceNow SPM · Planview · SharePoint · Teams     │
└──────────────────────────────────────────────────────────────────────┘
          Integration über MCP / APIs · LLM austauschbar · Betrieb im Kunden-Tenant
```

**Schicht 2 löst das Kernproblem aus Kapitel 2:** Hier entsteht der zentrale Wissensstand, den es vorher nicht gab. Ein Jira-Epic wird mit einem Meilenstein verknüpft, ein Meeting-Beschluss mit einem Risiko, eine SAP-Buchung mit einem Workstream. Erst so wird aus Fragmenten ein Gesamtbild.

---

## 6. Die Reise: Wingman → Autopilot → Mission Control

Kein Unternehmen springt von heute auf morgen in ein autonomes PMO. GROUNDTRUTH wird deshalb in **drei aufeinander aufbauenden Stufen** eingeführt. Jede Stufe liefert eigenständigen Nutzen, und nichts davon wird später weggeworfen.

```
   WINGMAN  ───────────────▶   AUTOPILOT  ───────────────▶   MISSION CONTROL
   "fliegt mit"                "fliegt selbst,               "steuert die
                                Pilot überwacht"              ganze Flotte"

   Wochen                      Monate                        Quartale
   Kein IT-Projekt             Leichtes IT-Projekt           Transformationsprogramm
   Projekt                     Programm                      Portfolio
```

### ✈️ Stufe 1: WINGMAN, die Entlastung ab Tag 1

> *Sarah bekommt einen Kollegen, der nie müde wird.*

**Leitidee:** Keine Integration, kein neues System. Gearbeitet wird nur mit dem, was ohnehin anfällt.

- **Input:** Teams-Transkripte, Jira-Exporte, bestehende Status-Templates, PowerPoint-Master des Kunden
- **Plattform:** Vorhandene Enterprise-KI des Kunden (M365 Copilot, Copilot Studio, Enterprise-Workspace eines LLM-Anbieters)
- **Lieferumfang:** Kuratierte Agenten- und Prompt-Bibliothek mit fertigen PMO-Workflows

| Agent | Ergebnis |
|---|---|
| Meeting Agent | Protokoll mit Entscheidungen, Actions und Risiken in Minuten |
| Status Writer | Statusbericht-Entwurf aus Jira-Export und Notizen |
| Deck Drafter | Folienentwurf für den Lenkungsausschuss im Kunden-Template |
| RAID Assistant | Vorschläge zur Pflege des RAID-Logs |

**Autonomie:** L1–L2 · **IT-Aufwand:** praktisch null · **Time-to-Value:** 2–4 Wochen
**Was sich ändert:** Sarahs Mittwochnacht wird kürzer. An der Stille-Post-Kette selbst ändert sich noch nichts. Sie wird nur schneller.

### 🛫 Stufe 2: AUTOPILOT, der berechnete Status

> *Die Kette wird kürzer. Der Status kommt nicht mehr vom Team Lead, sondern aus Jira.*

**Leitidee:** Agenten holen sich die Daten selbst. Der Status wird berechnet, nicht mehr geschrieben.

- **Konnektoren mit reinem Lesezugriff** zu Jira, Confluence, SharePoint, MS Project, Teams
- **Ground Truth Model Lite:** Milestones, Risks, Decisions, Actions, Dependencies
- Agenten laufen **ereignis- und zeitgesteuert** statt auf Knopfdruck

| Agent | Ergebnis |
|---|---|
| Status Engine | Ampel mit Begründung; der Projektleiter bestätigt oder widerspricht |
| Early Warning | Erkennt Signale: Blocker, Velocity-Einbruch, verschobene Abhängigkeiten |
| Deck Autopilot | Daten-gebundenes Deck, jede Zahl mit Quellenspur |
| Chaser | Erinnerungen bei überfälligen Actions (mit Freigabe) |
| Jira Hygiene | Datenqualitätsbericht mit Korrekturvorschlägen |

**Autonomie:** L2–L3 · **IT-Aufwand:** mittel · **Time-to-Value:** 8–12 Wochen
**Was sich ändert:** Das Firewall-Ticket aus dem Prolog wäre am zweiten Tag als Risiko erkannt worden und nicht nie.

### 🛰️ Stufe 3: MISSION CONTROL, das Nervensystem des Portfolios

> *Die Kette ist verschwunden. Alle schauen auf dieselbe Wahrheit.*

**Leitidee:** Das PMO wird zur datengetriebenen Entscheidungsmaschine für das gesamte Portfolio.

- Vollständiger **Knowledge Graph** über alle Programme
- Anbindung von Finanzen und Ressourcen: SAP PPM/CO, ServiceNow SPM, Planview/Clarity, Kapazitätsdaten
- **Schreibzugriff** in Quellsysteme innerhalb definierter Leitplanken
- **Compliance Packs** je Branche und ein **Agent Control Center** für Monitoring und Audit

| Agent | Ergebnis |
|---|---|
| Portfolio Strategist | Szenarien: *„Was passiert, wenn Programm X drei Monate rutscht?“* |
| Dependency Orchestrator | Kritischer Pfad über alle Programme, automatische Impact-Analyse |
| Finance Controller | Plan/Ist/Forecast, Frühwarnung bei Budgetabweichung |
| Capacity Planner | Ressourcenkonflikte über Programme hinweg |
| Compliance Agent | Prüfungsfeste Entscheidungshistorie |
| Ask the Portfolio | Natürliche Sprache für den Vorstand |

**Autonomie:** L3–L4 · **IT-Aufwand:** hoch · **Time-to-Value:** 6–12 Monate (schrittweise)
**Was sich ändert:** Der Lenkungsausschuss diskutiert nicht mehr, *ob* eine Zahl stimmt, sondern *was zu tun ist*.

### Die drei Stufen im Überblick

| | WINGMAN | AUTOPILOT | MISSION CONTROL |
|---|---|---|---|
| **Versprechen** | „Weniger Fleißarbeit“ | „Status ohne Statusmeeting“ | „Entscheiden statt berichten“ |
| **Stille-Post-Kette** | wird schneller | wird kürzer | wird ersetzt |
| **Datenzugriff** | Manueller Export | API, lesend | API, lesend & schreibend |
| **Scope** | Projekt | Programm | Portfolio |
| **Autonomie** | L1–L2 | L2–L3 | L3–L4 |
| **IT-Beteiligung** | Kaum | Security & Integration | Plattform-Partnerschaft |
| **Dauer** | 2–4 Wochen | 2–3 Monate | 6–12 Monate |
| **Geschäftsmodell** | Festpreis-Paket | Projekt + Retainer | Managed Agentic PMO Service |

---

## 7. Vertrauen ist eingebaut: Governance & Autonomie-Level

Kein Vorstand übergibt die Programmsteuerung einer Blackbox. Deshalb arbeitet GROUNDTRUTH mit **expliziten Autonomie-Leveln** pro Agent und pro Kunde, ähnlich wie beim autonomen Fahren:

| Level | Der Agent darf … | Beispiel |
|---|---|---|
| **L1** | zusammenfassen | Meeting-Protokoll |
| **L2** | vorschlagen | Status-Ampel mit Begründung |
| **L3** | handeln mit Freigabe | Jira-Ticket anlegen, Mail an Stakeholder |
| **L4** | handeln innerhalb von Leitplanken | Reminder, Datenhygiene, Dashboard-Refresh |

**Weitere Leitplanken:**
- **Rückverfolgbarkeit:** Jede Aussage, jede Zahl und jede Ampel verweist auf ihre Quelle.
- **Berechtigungen werden aus den Quellsystemen übernommen:** Wer ein Jira-Projekt nicht sehen darf, sieht es auch in GROUNDTRUTH nicht.
- **Betrieb im Kunden-Tenant:** Daten verlassen die Kundenumgebung nicht; das LLM ist austauschbar.
- **Mitbestimmung von Anfang an:** Sobald Agenten Aktivitätsdaten auswerten, ist der Betriebsrat einzubinden (§ 87 BetrVG). GROUNDTRUTH misst **Arbeit, nicht Menschen**, und diese Haltung wird in einer Betriebsvereinbarung festgeschrieben.
- **EU AI Act:** Transparenz und menschliche Aufsicht sind Teil der Architektur, keine Ergänzung im Nachhinein.

---

## 8. Die Menschen im neuen PMO

GROUNDTRUTH macht das PMO nicht überflüssig. Es nimmt ihm die Arbeit ab, für die es nie gedacht war.

| Rolle heute | Rolle mit GROUNDTRUTH | Fokus |
|---|---|---|
| PMO-Analyst:in | **Agent Operator** | Kuratiert Agenten-Ergebnisse, pflegt Regeln und Templates |
| PMO-Lead | **Decision Architect** | Gestaltet Governance, Eskalationslogik, Entscheidungsvorlagen |
| *(neu)* | **Ground Truth Steward** | Verantwortet Datenmodell und Datenqualität |
| Projektleiter:in | **Status-Owner statt Status-Schreiber** | Bestätigt oder widerspricht dem berechneten Status, mit Begründung |

Die RACI-Matrix bekommt eine neue Spalte: **Agent**.

---

## 9. Branchen: Wo Ground Truth Pflicht ist

In regulierten Industrien ist eine nachvollziehbare, gemeinsame Wahrheit nicht nur effizienter. Sie wird oft **verlangt**.

| Branche | Typische Programme | Treiber | Was GROUNDTRUTH zusätzlich liefert |
|---|---|---|---|
| **Banken** | Kernbank-Modernisierung, Regulatorik | DORA, MaRisk, BAIT | Prüfungsfeste Entscheidungshistorie, Dokumentation der LLM-Auslagerung |
| **Versicherungen** | Bestandsmigration, Kernsystem-Erneuerung | Solvency II, VAIT | Dependency-Management über Migrationswellen |
| **Pharma** | Systemeinführungen, Werkserweiterungen | GxP, CSV/CSA | Audit Trail, validierte Agenten-Workflows, Change Control |
| **Manufacturing** | S/4-Transformation, Werks-Rollouts | Multi-Site-Komplexität | Rollout-Steuerung über Standorte, SAP-Integration |

---

## 10. Epilog: Montag, 8:47 Uhr, ein Jahr später

Sarah öffnet Teams. Der Wochenüberblick ist schon da:

> **Lagebild KW 23 · Programm Phoenix**
> 12 von 14 Workstreams im Plan *(bestätigt durch die Status-Owner)*.
> ⚠️ **Workstream 7:** Go-Live Q2 gefährdet. Ursache: fehlende Firewall-Freigabe, Blocker seit 3 Tagen ([JIRA-4711](#)). Betroffen: Meilenstein M4 und indirekt Workstream 9 (Abhängigkeit D-17).
> 💡 **Entscheidungsvorschlag für den Lenkungsausschuss:** Eskalation an den CISO bis Mittwoch, alternativ Verschiebung M4 um 3 Wochen (Kosten-Impact: siehe Szenario B).
> 📎 Deck für Donnerstag: Entwurf bereit, 9 Folien, alle Zahlen mit Quelle.

Sarah verbringt ihren Montag damit, mit dem CISO-Büro zu telefonieren. Am Donnerstag dauert der Lenkungsausschuss 35 Minuten. **Es wird eine Entscheidung getroffen.**

Der Entwickler aus Workstream 7 hat übrigens nie ein Status-Template ausgefüllt. Er hat einfach sein Ticket geschrieben, **und es ist angekommen.**

---

## 11. Status dieses Repositories

Dieses Repository steht am Anfang. Aktuell enthält es die **Vision und Story** von GROUNDTRUTH. Als Nächstes geplant:

- [ ] `docs/`: Konzeptpapiere je Stufe (Wingman, Autopilot, Mission Control)
- [ ] `model/`: Ground Truth Model, das kanonische PMO-Datenmodell
- [ ] `wingman/`: Agenten- und Prompt-Bibliothek für Stufe 1
- [ ] `templates/`: PowerPoint- und Status-Templates
- [ ] `connectors/`: MCP-Konnektoren (Jira, Confluence, SharePoint, MS Project)
- [ ] `governance/`: Autonomie-Level-Framework, Muster-Betriebsvereinbarung, AI-Act-Checkliste

---

<p align="center"><b>GROUNDTRUTH</b>: Die Wahrheit steckt in der Arbeit. Wir sorgen dafür, dass sie ankommt.</p>
