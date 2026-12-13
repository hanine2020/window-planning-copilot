# 04 · User stories and acceptance criteria

Format: INVEST stories with Given / When / Then acceptance criteria (AC).
Each AC is covered by a UAT case in `09-uat-test-scenarios.md` and an automated test in `tests/`.

### US-01 · Capacity-aware loading date
**As a** production planner **I want** each release to get a loading day calculated from station capacity
and the IGU arrival date **so that** the dates we promise are dates the factory can keep.
- **AC1** Given the plan is calculated, When I look at any station, Then no two operations overlap and each release follows its routing order. *(TC-01)*
- **AC2** Given a release's IGUs arrive on day 4, When the plan is calculated, Then its glazing does not start before day 5. *(TC-02)*
- **AC3** Given a release finishes on a Thursday, When its loading day is calculated, Then it is the next Friday; if it finishes on a Friday, the next Tuesday. *(TC-03)*

### US-02 · Machine breakdown
**As a** planner **I want** to enter "WELD down day 2 at 4h for 12h" **so that** the plan is updated in seconds instead of hours.
- **AC1** Given a breakdown is entered, When the plan is recalculated, Then no operation is scheduled on that station during the downtime. *(TC-04)*
- **AC2** Given work already started before today, When I re-plan, Then that work keeps its times (except the job interrupted by the breakdown). *(TC-07)*

### US-03 · IGU supplier delay
**As a** planner **I want** to enter an IGU delay for a release **so that** I see which loading dates move and can tell the PM the same day.
- **AC1** Given IGUs for R02 are 3 days late, When I enter the delay, Then R02's loading day moves later and the reason code is IGU_DELAY. *(TC-05)*
- **AC2** Given a release becomes late, When the result is shown, Then the screen lists the PMs to notify.

### US-04 · Rush order with visible impact
**As a** planner **I want** to see who pays for a rush order before I accept it **so that** the trade-off is agreed, not hidden.
- **AC1** Given R07 is rushed to day 7, When I apply it, Then R07 loads on or before day 7 and every release that slips is listed with its days of slip. *(TC-06)*
- **AC2** Given I made a mistake, When I click Undo, Then the previous plan is restored. *(TC-12)*

### US-05 · Remake after a defect
**As a** QA lead **I want** a remake to be scheduled with top priority and a new IGU lead time **so that** the customer gets complete windows as early as possible.
- **AC1** Given 10 units of R01 fail QC on day 2, When I enter the remake, Then a remake release is created with rush priority and IGU arrival on day 5 (3-day assumed lead time). *(TC-08)*

### US-06 · Promise check for a new order
**As a** project manager **I want** to check whether a new order can load by a requested day before I promise it **so that** I don't over-promise.
- **AC1** Given a new order, When I run the promise check, Then I see the earliest loading day, whether it meets the request, and which releases would slip. *(TC-09)*
- **AC2** Given I run a promise check, When it finishes, Then the live plan has not changed. *(TC-09)*

### Open questions for the Product Owner
- Should a rush order always require PM approval from the releases that slip?
- Is "loading day" the right promise, or do customers care about the site delivery date?
- Should IGU delays come automatically from the supplier portal instead of manual entry?
