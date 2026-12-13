# 09 · UAT test scenarios

Run on the deployed app on **[date]**. Automated versions: `tests/test_planner.py` (12 tests).

| TC | Story | Scenario | Steps | Expected | Result |
|---|---|---|---|---|---|
| TC-01 | US-01 | Plan is feasible | Open Overview | No overlaps on any station; routing order kept | Pass |
| TC-02 | US-01 | Glazing waits for IGU | Check R06 (IGU day 4) on the Gantt | GLAZE for R06 starts on day 5 or later | Pass |
| TC-03 | US-01 | Loading days | Check planned load column | Only Tuesdays and Fridays | Pass |
| TC-04 | US-02 | Welder breakdown | Planner → `WELD down day 2 at 4h for 12h` | Red block on Gantt; no WELD work inside it; slipped releases listed | Pass |
| TC-05 | US-03 | IGU delay | `igu delay R02 3 days` | R02 later, reason IGU_DELAY, PM warning shown | Pass |
| TC-06 | US-04 | Rush order | `rush R07 due day 7` | R07 on day 7; 5 slipped releases listed | Pass |
| TC-07 | US-02 | Freeze rule | Apply any event on day 2 | Day-1 operations keep their times | Pass |
| TC-08 | US-05 | Remake | `remake R01 10 units` | New R01-RMK1 release, rush, IGU day 5 | Pass |
| TC-09 | US-06 | Promise check | Promise check: 40 PVC windows, double, IGU day 4, day 10 | Earliest day + slipped list; live plan unchanged | Pass |
| TC-10 | — | Invalid input | `OVEN down day 2 for 4h` | Clear error; plan unchanged | Pass |
| TC-11 | — | As-is vs to-be | Open As-is vs to-be | To-be on-time % higher than as-is | Pass |
| TC-12 | US-04 | Undo | Apply rush, click Undo | Previous plan restored | Pass |

## Defects found during my own testing
| # | Found in | Problem | Fix |
|---|---|---|---|
| D-01 | [fill in] | [what you saw] | [what you changed] |

*Record at least one real defect you find. Don't invent one.*
