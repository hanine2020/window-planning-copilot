# 06 · Exception scenarios

Results below are from the prototype on the synthetic order book (event entered on working day 2).

| ID | Trigger | System behaviour | Result in prototype | Owner | Notify |
|---|---|---|---|---|---|
| EX-01 | **Machine breakdown**: welder down 12 h | Block the station, re-plan, keep started work | 4 releases slip 2–3 days; on-time 100% → 60% | Planner, shift lead | PMs of late releases |
| EX-02 | **Glazing line down** for a full day | Same as EX-01 | 1 release slips 3 days | Planner | PM |
| EX-03 | **IGU supplier delay**: R02 +3 days | Move glazing and later steps, free the glazing slot for others | R02 slips 3 days; R03 moves 3 days earlier | Purchasing → planner | PM of R02 |
| EX-04 | **Rush order**: R07 to day 7 | Re-prioritise and list who slips | R07 meets day 7; 5 releases slip; on-time 50% | Planner + PM approval | PMs of slipped releases |
| EX-05 | **Remake**: 10 units of R01 fail QC | New rush release with new IGU lead time | Remake loads on time; 3 releases slip | QA, planner | PM if late |
| EX-06 | **New order** (promise check) | Simulate without changing the plan | Earliest day shown; slipped releases listed | PM | — |
| EX-07 | **Invalid input** (unknown station or release, non-loading day) | Reject with a help message, plan unchanged | Covered by TC-10 | IT | — |

**Insight for the PO:** a rush order costs more than a breakdown in this order book. That is a strong
argument for a rush approval rule (process change) before building more features.
