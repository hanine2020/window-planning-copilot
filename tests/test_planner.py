"""Automated versions of the UAT scenarios in docs/09-uat-test-scenarios.md."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from planner import (HOURS_PER_DAY, Order, Planner, is_load_day, kpis,  # noqa: E402
                     load_data, load_day_after, parse, summarize)


@pytest.fixture
def planner():
    orders, routing, _ = load_data()
    return Planner(orders, routing)


def overlaps(ops):
    by_station = {}
    for op in ops:
        by_station.setdefault(op.station, []).append((op.start, op.end))
    for blocks in by_station.values():
        blocks.sort()
        for (s1, e1), (s2, _) in zip(blocks, blocks[1:]):
            if s2 < e1 - 1e-9:
                return True
    return False


def test_tc01_baseline_plan_is_feasible(planner):
    assert not overlaps(planner.ops)
    for o in planner.orders:                 # routing order respected
        mine = sorted((op for op in planner.ops if op.release_id == o.release_id), key=lambda x: x.seq)
        for a, b in zip(mine, mine[1:]):
            assert b.start >= a.end - 1e-9


def test_tc02_glazing_never_before_igu_arrival(planner):
    for o in planner.orders:
        glaze = [op for op in planner.ops if op.release_id == o.release_id and op.station == "GLAZE"]
        assert glaze[0].start >= o.igu_eta_day * HOURS_PER_DAY - 1e-9


def test_tc03_load_dates_are_tuesday_or_friday():
    assert is_load_day(2) and is_load_day(5) and not is_load_day(3)
    assert load_day_after(4 * HOURS_PER_DAY) == 5      # finishes end of Thu -> Fri
    assert load_day_after(5 * HOURS_PER_DAY) == 7      # finishes end of Fri -> next Tue


def test_tc04_breakdown_blocks_the_station(planner):
    e = parse("WELD down day 2 at 4h for 12h", planner, today=2)
    planner.apply(e)
    s, end = e.params["start"], e.params["end"]
    for op in planner.ops:
        if op.station == "WELD":
            assert op.end <= s + 1e-9 or op.start >= end - 1e-9
    assert not overlaps(planner.ops)


def test_tc05_igu_delay_moves_only_what_it_must(planner):
    diff = planner.apply(parse("igu delay R02 3 days", planner, today=2))
    row = diff.set_index("release_id").loc["R02"]
    assert row.load_day_after > row.load_day_before
    assert row.reason_code.startswith("IGU_DELAY")


def test_tc06_rush_order_is_pulled_forward_and_impact_is_listed(planner):
    diff = planner.apply(parse("rush R07 due day 7", planner, today=2)).set_index("release_id")
    assert diff.loc["R07", "load_day_after"] <= 7
    assert (diff.slip_days > 0).any()        # the planner can see who pays for the rush


def test_tc07_started_work_is_frozen(planner):
    started = [op for op in planner.ops if op.start < HOURS_PER_DAY]   # started on day 1
    planner.apply(parse("rush R10", planner, today=2))
    after = {(op.release_id, op.seq): (op.start, op.end) for op in planner.ops}
    for op in started:
        assert after[(op.release_id, op.seq)] == (op.start, op.end)


def test_tc08_remake_gets_priority_and_new_igu_lead_time(planner):
    planner.apply(parse("remake R01 10 units", planner, today=2))
    rmk = [o for o in planner.orders if o.release_id.startswith("R01-RMK")][0]
    assert rmk.rush and rmk.igu_eta_day == 5


def test_tc09_promise_check_does_not_change_the_plan(planner):
    before = summarize(planner.orders, planner.ops).planned_load_day.tolist()
    res = planner.promise(Order("NEW", "Test", "PVC_WINDOW", 40, "TRIPLE", 4, 10), today=2)
    assert summarize(planner.orders, planner.ops).planned_load_day.tolist() == before
    assert is_load_day(res["load_day"])


def test_tc10_invalid_commands_are_rejected_with_help(planner):
    for bad in ["OVEN down day 2 for 4h", "rush R99", "rush R07 due day 8", "make it faster"]:
        with pytest.raises(ValueError):
            parse(bad, planner, today=2)


def test_tc11_to_be_rule_beats_as_is_fifo():
    orders, routing, _ = load_data()
    assert kpis(orders, Planner(orders, routing).ops)["on_time_pct"] > \
        kpis(orders, Planner(orders, routing, rule="FIFO").ops)["on_time_pct"]


def test_tc12_undo_restores_previous_plan(planner):
    before = summarize(planner.orders, planner.ops).planned_load_day.tolist()
    planner.apply(parse("rush R07 due day 7", planner, today=2))
    planner.undo()
    assert summarize(planner.orders, planner.ops).planned_load_day.tolist() == before
