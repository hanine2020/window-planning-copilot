# 01 · Problem statement

> Fictional case. NorthPane Windows and all figures are synthetic.

## Context
NorthPane Windows makes custom PVC and aluminium windows and doors in one EU plant for commercial
projects in North America (senior living, hotels, student housing). Projects are delivered in
**releases** (for example one building or a few floors). Each release is loaded into a container on a
**Tuesday or Friday** and shipped to the job site.

## Problem
Project managers promise container loading dates using fixed lead times. The production plan is kept in a
spreadsheet, first come first served. It does not account for:

| # | Exception | What happens today |
|---|---|---|
| 1 | **Late insulated glass units (IGUs)** | Glazing waits, frames pile up, the container date is missed and the PM finds out late. |
| 2 | **Rush orders** | A release jumps the queue at the bottleneck. Other releases slip, but their PMs are not told. |
| 3 | **Machine breakdowns** | The planner re-plans by hand. It takes 1–2 hours and the new dates are guesses. |

## Impact (synthetic baseline, 10 releases)
- With the first-come-first-served rule, **70% of releases are planned on time** (3 late, 7 days late in total).
- Answering "can we load this by Friday?" takes **1–2 hours** of spreadsheet work.
- A single 12-hour welder breakdown pushes **4 releases** back by 2–3 days each.

## Goal (90 days after go-live)
- **≥ 90%** of releases loaded on or before their first promised date.
- Promise question answered in **< 5 minutes**.
- PMs of affected releases notified **the same day** an exception is entered.

## Out of scope
Cutting optimisation, ocean transit, pricing, shop-floor data collection.
