# 08 · Solution options and MVP

Not every problem needs a new feature. Options from cheapest to most expensive:

| Option | What it is | Effort | Solves | Doesn't solve | Decision |
|---|---|---|---|---|---|
| A. Process change | Rush orders need approval from the PMs whose releases slip; daily 10-minute exception review | Low | Hidden cost of rush orders | Slow manual re-planning | **Do now** |
| B. Configuration | Keep routing times, station hours and IGU dates as master data in the existing system | Low–Medium | Data foundation for any calculation | No automatic re-plan | **Do now (prerequisite)** |
| C. Automation | Nightly job compares IGU dates and station load with promised dates and emails an "at risk" list | Medium | Early warning for IGU delays and overloads | Interactive what-if | **MVP** |
| D. New feature | Interactive re-plan and promise check in the planning module (this prototype) | High | Full problem | — | **Phase 2, after A–C show value** |

## MoSCoW for the MVP
- **Must:** BR-01 to BR-06, US-01, US-02, US-03, reason codes (BR-09)
- **Should:** US-04 rush impact, US-05 remakes
- **Could:** US-06 promise check, split releases, overtime suggestions
- **Won't (now):** optimisation algorithms, cutting optimisation, ocean transit dates

## Why a transparent rule instead of an optimiser
The As-is vs to-be page shows that changing only the **planning rule** (due date first, IGU as a
constraint) takes on-time releases from 70% to 100% on the same order book. Planners can explain a
simple rule to PMs; a black-box optimiser is harder to trust and to support.
