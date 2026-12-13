# 10 · Success metrics after release

The goal is to check that the **business problem** is solved, not only that the feature was delivered.

| Metric | Baseline (synthetic) | Target | How measured | When |
|---|---|---|---|---|
| Releases loaded on or before the first promised day | 70% | ≥ 90% | Promised vs actual loading day | 30 / 60 / 90 days |
| Time to answer "can we load by X?" | 1–2 h | < 5 min | Sample of planner requests | 2 weeks after go-live |
| Re-plan time after an exception | 1–2 h | < 10 min | Planner time log | 2 weeks |
| Date changes with a reason code | ~0% | 100% | Field completeness | Weekly |
| PMs informed the same day | Unknown | 100% | Notification log | Monthly |
| Planner adoption | — | ≥ 80% of promises via the tool | Usage log | 30 days |

**Guardrail:** glazing-line utilisation should not drop. A tool that pads every date would look
"on time" while leaving capacity idle.

**Follow-up:** 30 days after go-live, review results with planners and PMs and decide whether
phase 2 (option D) is still needed.
