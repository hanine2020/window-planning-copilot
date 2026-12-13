# 11 · AI usage and validation log

Claude (Anthropic) generated the first version of the analysis, data and code, and tested it.
I then reviewed the output against the business rules, ran the app and the tests, and checked my
understanding of each part. This log records what went wrong and what was changed.

| # | Task | Tool | What I asked | What AI produced | Problem found | Found by | How it was checked | What was changed |
|---|---|---|---|---|---|---|---|---|
| 1 | Synthetic data | Claude | A fictional window-factory planning case with late glass, rush orders and breakdowns | Order, routing and station CSVs | First version had so much spare capacity that every release was on time, even after exceptions. The case didn't show the business problem | Claude, while testing | Ran the KPIs for the as-is rule, the to-be rule and each exception | Raised glazing and welding times and order sizes: as-is 70% on time, to-be 100%, and exceptions now cause visible slips (docs/06) |
| 2 | Streamlit app | Claude | A 5-page app with a planner, promise check and as-is vs to-be view | `app.py` using `use_container_width=True` | Streamlit warned this setting will be removed, so the app could break on a newer Streamlit version after deployment | Claude, with Streamlit's test runner | Ran every page in Streamlit's test runner and read the warnings | Replaced it with `width="stretch"` and set `streamlit>=1.50` in requirements.txt; re-ran all pages without errors |
| 3 | Scheduling logic | Claude | Re-plan after an exception and show what moved | Serial scheduler with a before/after table | After `remake R01 10 units`, R07 moved 3 days *earlier* although nothing about R07 changed. After `igu delay R02 3 days`, R03 also moved 3 days earlier | Claude, while testing | Compared before/after loading days in the Planner page | Kept it: freed or reshuffled capacity lets other releases move up. It is labelled "pulled forward" in the reason code and listed as an open question for the PO: should re-planning only ever move releases later? |
| 4 | Understanding the model | Claude | Explain the to-be diagram, release R06 and "IGU ETA" | Explanations of the flowchart, release IDs and ETA | No error, but I needed to confirm the explanation matched the data | Me | Checked R06 in data/orders.csv (IGU day 4) and on the Gantt chart: glazing starts on day 5 or later, as BR-02 says (TC-02) | Nothing changed; I rewrote the doc wording I couldn't explain in my own words |
| 5 | GitHub Pages diagram | Claude | A case-study page with the to-be process diagram | `docs/index.html` loading Mermaid from a CDN | Claude couldn't preview the diagram, because its test environment blocked the CDN | Claude | I opened the live Pages site on desktop and phone | [Write what you saw: renders correctly / fixed X] |

## Examples of errors worth watching for
- Acceptance criteria with untestable words ("quickly", "appropriate"): replace them with numbers.
- Scheduling code that counts calendar days instead of working days.
- Glazing scheduled before the IGUs arrive (breaks BR-02).
- Claims about a real company's systems that can't be verified.
- Mermaid labels with brackets or quotes that break GitHub rendering.

## My rules for AI
1. Verify facts against sources.
2. Test every generated function.
3. Never paste confidential data into AI tools.