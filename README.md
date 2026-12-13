# 🪟 Window Planning Copilot

**Capacity-aware production planning for a made-to-order window factory: a systems analysis case study with a working prototype.**

**▶ [Live app](https://YOUR-APP.streamlit.app)** · **[Case study page](https://YOUR-USERNAME.github.io/window-planning-copilot/)** · **[Analysis docs](docs/)** · [LinkedIn](https://www.linkedin.com/in/haneen-djebbi/)

> **Disclaimer:** independent portfolio exercise. *NorthPane Windows* is fictional and all data is synthetic.
> Not based on, and makes no claims about, any real company's systems, data or processes.

![Planner page](docs/img/planner.png)

## What this shows
- **Requirements:** problem statement, stakeholders, 6 user stories with Given/When/Then acceptance criteria, 10 business rules
- **Workflows and data:** as-is and to-be process maps, exception scenarios, data flows between modules
- **Delivery:** options analysis (process vs configuration vs automation vs feature), MVP scope, 12 UAT scenarios, success metrics, AI validation log

## The problem (fictional)
Project managers promise container loading dates using fixed lead times. The spreadsheet plan ignores
three weekly exceptions: **late insulated glass units (IGUs)**, **rush orders** and **machine breakdowns**.
In the synthetic order book, the as-is first-come-first-served rule plans only **70%** of releases on time.

## To-be process
```mermaid
flowchart LR
  B1[Release approved] --> B2[Check IGU arrival date]
  B2 --> B3[Finite capacity check per station]
  B3 --> B4{Loadable by requested day}
  B4 -- Yes --> B5[Propose Tue or Fri loading day]
  B4 -- No --> B6[Show earliest day and limiting factor]
  B5 --> B8[Date confirmed]
  B6 --> B8
  B8 --> B9{Exception entered}
  B9 -- IGU delay, rush, breakdown, remake --> B10[Re-plan, started work frozen]
  B10 --> B11[Moved releases with reason code, PMs notified]
```

## Key decisions
1. **Rule before optimiser.** Changing only the planning rule (due date first, IGU dates as a constraint) takes on-time releases from 70% to 100% on the same order book. A transparent rule is easier for planners to trust.
2. **Process change first.** A rush order costs more than a breakdown here (5 releases slip), so the first recommendation is a rush approval rule, not more software.
3. **Freeze rule.** Work that has started is never moved when re-planning, so the shop floor gets a stable plan.
4. **Promise check doesn't touch the live plan.** PMs can ask "what if" safely.

## The prototype
| Page | What it does |
|---|---|
| Overview | Problem, KPIs, Gantt chart of the current plan |
| Planner | Type an event (`WELD down day 2 at 4h for 12h`, `igu delay R02 3 days`, `rush R07 due day 7`, `remake R01 10 units`). See what moved and why |
| Promise check | Can a new order load by the requested day? Which releases would slip? |
| As-is vs to-be | Same orders, two planning rules, compared |

## Analysis docs
| # | Document | Purpose |
|---|---|---|
| 01 | [Problem statement](docs/01-problem-statement.md) | Problem, impact, goals, scope |
| 02 | [Stakeholders](docs/02-stakeholders.md) | Who is affected and what they need |
| 03 | [Process maps](docs/03-process-as-is-to-be.md) | As-is, to-be, release status |
| 04 | [User stories](docs/04-user-stories.md) | Stories with acceptance criteria |
| 05 | [Business rules](docs/05-business-rules.md) | Rules and where the code enforces them |
| 06 | [Exception scenarios](docs/06-exception-scenarios.md) | 7 exceptions with prototype results |
| 07 | [Data flows](docs/07-data-flow.md) | Module dependencies and data owners |
| 08 | [Solution options](docs/08-solution-options.md) | Options analysis and MVP |
| 09 | [UAT](docs/09-uat-test-scenarios.md) | 12 test scenarios and results |
| 10 | [Success metrics](docs/10-success-metrics.md) | How to check the problem is solved |
| 11 | [AI usage log](docs/11-ai-usage-log.md) | Where AI helped and what I corrected |

## Run it locally
```bash
pip install -r requirements.txt
python -m pytest          # 12 tests, one per UAT scenario
streamlit run app.py
```

## Limitations
Synthetic data, deterministic processing times, one machine per station, no setup times, simple serial scheduler.

## Credits
Project structure inspired by [Muat01/production-scheduling-copilot](https://github.com/Muat01/production-scheduling-copilot) (MIT).
All code and analysis in this repository were written for this case study.

**Author:** Haneen Djebbi · built in one day as a scoped exercise.
