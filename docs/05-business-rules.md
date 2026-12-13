# 05 · Business rules

All rules are **assumptions** for this fictional case and would be confirmed with stakeholders.

| ID | Rule | Where it is enforced |
|---|---|---|
| BR-01 | Every release follows its product routing in order (saw → machining → weld or crimp → clean → hardware → glazing → QC). | `planner.schedule` |
| BR-02 | Glazing cannot start before the day after the IGUs arrive (1 day for receiving inspection). | `planner.schedule` |
| BR-03 | Triple glazing takes 25% longer on the glazing line than double glazing. | `planner.op_hours` |
| BR-04 | Each station is one resource working 16 hours a day (two shifts), Monday to Friday. | `data/stations.csv` |
| BR-05 | Containers are loaded on Tuesday and Friday. A release loads on the first loading day after the day it finishes. | `planner.load_day_after` |
| BR-06 | When re-planning, work that has already started is frozen. The only exception is a job interrupted by a breakdown. | `Planner._replan` |
| BR-07 | Remakes get rush priority and need new IGUs (assumed 3 working days). | `planner.parse` |
| BR-08 | Planning priority: rush first, then earliest promised loading day, then customer priority. | `planner.sort_key` |
| BR-09 | Every change to a loading day is stored with a reason code (BREAKDOWN, RUSH, IGU_DELAY, NEW_ORDER, REMAKE). | `Planner.compare` |
| BR-10 | A rush due date must be a loading day (Tuesday or Friday). | `planner.parse` |
