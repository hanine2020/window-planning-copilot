"""Planning engine for the fictional NorthPane Windows factory.

Time is measured in working hours from the start of working day 1.
One working day = 16 hours (two shifts, 06:00-22:00), Monday to Friday.
Day k covers hours [(k-1)*16, k*16).
"""
from __future__ import annotations

import copy
import math
import re
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd

HOURS_PER_DAY = 16
LOAD_WEEKDAYS = {1, 4}          # BR-05: containers are loaded on Tuesday and Friday
START_DATE = datetime(2027, 1, 4, 6, 0)   # a Monday, 06:00 (fictional plan start)
DATA = Path(__file__).parent / "data"


# ---------------------------------------------------------------- data model
@dataclass
class Order:
    release_id: str
    project: str
    family: str
    units: int
    glazing: str           # DOUBLE or TRIPLE
    igu_eta_day: int       # working day the insulated glass units arrive
    due_day: int           # promised container loading day
    priority: int = 2      # 1 = most important customer project
    rush: bool = False


@dataclass
class Op:
    release_id: str
    seq: int
    station: str
    start: float
    end: float


@dataclass
class Event:
    kind: str              # BREAKDOWN, RUSH, IGU_DELAY, NEW_ORDER, REMAKE
    day: int               # working day on which the event becomes known
    text: str
    params: dict = field(default_factory=dict)


def load_data(folder: Path = DATA):
    orders = [Order(**r) for r in pd.read_csv(folder / "orders.csv").to_dict("records")]
    routing = pd.read_csv(folder / "routing.csv")
    stations = pd.read_csv(folder / "stations.csv")
    return orders, routing, stations


# ------------------------------------------------------------------ helpers
def day_of(hour: float) -> int:
    """Working day (1-based) in which a given hour falls."""
    return int(hour // HOURS_PER_DAY) + 1


def is_load_day(day: int) -> bool:
    return (day - 1) % 5 in LOAD_WEEKDAYS


def load_day_after(finish_hour: float) -> int:
    """BR-05: a release is loaded on the first loading day AFTER the day it finishes."""
    d = day_of(finish_hour - 1e-9) + 1
    while not is_load_day(d):
        d += 1
    return d


def to_datetime(hour: float) -> datetime:
    """Convert working hours to a calendar datetime (skips nights and weekends)."""
    day_index = int(hour // HOURS_PER_DAY)
    within = hour - day_index * HOURS_PER_DAY
    weeks, weekday = divmod(day_index, 5)
    return START_DATE + timedelta(days=weeks * 7 + weekday, hours=within)


def day_to_date(day: int) -> str:
    return to_datetime((day - 1) * HOURS_PER_DAY).strftime("%a %d %b")


def op_hours(order: Order, minutes_per_unit: float, station: str) -> float:
    factor = 1.25 if (station == "GLAZE" and order.glazing == "TRIPLE") else 1.0  # BR-03
    return round(order.units * minutes_per_unit * factor / 60, 2)


# --------------------------------------------------------------- scheduler
class Station:
    def __init__(self):
        self.busy: list[tuple[float, float]] = []

    def earliest_slot(self, ready: float, duration: float) -> float:
        """First start >= ready where [start, start+duration) overlaps no busy block."""
        t = ready
        for s, e in sorted(self.busy):
            if t + duration <= s + 1e-9:
                break
            if e > t:
                t = e
        return t

    def book(self, start: float, end: float):
        self.busy.append((start, end))


def sort_key(rule: str):
    if rule == "FIFO":                  # as-is: first come, first served (spreadsheet)
        return lambda o, i: (i,)
    # to-be: rush first, then earliest promised date, then customer priority
    return lambda o, i: (0 if o.rush else 1, o.due_day, o.priority, i)


def schedule(orders, routing, *, downtime=None, frozen=None, not_before=0.0, rule="EDD"):
    """Serial schedule: place each release's operations, in routing order, at the
    earliest free slot. Respects downtime, frozen (already started) work and IGU ETA."""
    stations: dict[str, Station] = {s: Station() for s in routing.station.unique()}
    for st, s, e in downtime or []:
        stations[st].book(s, e)
    ops: list[Op] = []
    done_seq: dict[str, tuple[int, float]] = {}
    for op in frozen or []:                      # BR-06: started work is not moved
        stations[op.station].book(op.start, op.end)
        ops.append(op)
        seq, end = done_seq.get(op.release_id, (0, 0.0))
        done_seq[op.release_id] = (max(seq, op.seq), max(end, op.end))

    key = sort_key(rule)
    ordered = [o for _, o in sorted(enumerate(orders), key=lambda p: key(p[1], p[0]))]
    for order in ordered:
        route = routing[routing.family == order.family].sort_values("seq")
        last_seq, t = done_seq.get(order.release_id, (0, 0.0))
        t = max(t, not_before) if last_seq < len(route) else t
        for r in route.itertuples():
            if r.seq <= last_seq:
                continue
            ready = t
            if r.station == "GLAZE":             # BR-02: glazing waits for the IGUs
                ready = max(ready, order.igu_eta_day * HOURS_PER_DAY)
            dur = op_hours(order, r.min_per_unit, r.station)
            start = stations[r.station].earliest_slot(ready, dur)
            stations[r.station].book(start, start + dur)
            ops.append(Op(order.release_id, r.seq, r.station, start, start + dur))
            t = start + dur
    return ops


def summarize(orders, ops) -> pd.DataFrame:
    rows = []
    for o in orders:
        mine = [op for op in ops if op.release_id == o.release_id]
        finish = max(op.end for op in mine)
        load = load_day_after(finish)
        rows.append({
            "release_id": o.release_id, "project": o.project, "family": o.family,
            "units": o.units, "glazing": o.glazing, "igu_eta_day": o.igu_eta_day,
            "due_day": o.due_day, "planned_load_day": load,
            "days_late": max(0, load - o.due_day),
            "on_time": load <= o.due_day, "rush": o.rush,
        })
    return pd.DataFrame(rows)


def kpis(orders, ops) -> dict:
    s = summarize(orders, ops)
    busy: dict[str, float] = {}
    for op in ops:
        busy[op.station] = busy.get(op.station, 0) + (op.end - op.start)
    horizon = max(op.end for op in ops)
    bottleneck = max(busy, key=busy.get)
    return {
        "releases": len(s),
        "on_time_pct": round(100 * s.on_time.mean()),
        "late_releases": int((~s.on_time).sum()),
        "total_days_late": int(s.days_late.sum()),
        "bottleneck": bottleneck,
        "bottleneck_util_pct": round(100 * busy[bottleneck] / horizon),
        "last_finish_day": day_of(horizon - 1e-9),
    }


# ---------------------------------------------------------------- planner
class Planner:
    """Holds the current plan and applies exception events one by one."""

    def __init__(self, orders, routing, rule="EDD"):
        self.base_orders = copy.deepcopy(orders)
        self.routing = routing
        self.rule = rule
        self.reset()

    def reset(self):
        self.orders = copy.deepcopy(self.base_orders)
        self.downtime: list[tuple[str, float, float]] = []
        self.ops = schedule(self.orders, self.routing, rule=self.rule)
        self.history: list[tuple[Event, list, list, list]] = []

    # --- core replanning with freeze rule
    def _replan(self, event: Event):
        t = (event.day - 1) * HOURS_PER_DAY
        frozen = [op for op in self.ops if op.start < t - 1e-9]
        if event.kind == "BREAKDOWN":            # job on the broken station is interrupted
            st, s, e = event.params["station"], event.params["start"], event.params["end"]
            frozen = [op for op in frozen if not (op.station == st and op.end > s)]
        new_ops = schedule(self.orders, self.routing, downtime=self.downtime,
                           frozen=frozen, not_before=t, rule=self.rule)
        return new_ops

    def apply(self, event: Event) -> pd.DataFrame:
        before_orders = copy.deepcopy(self.orders)
        before_ops, before_down = self.ops, list(self.downtime)
        p = event.params
        if event.kind == "BREAKDOWN":
            self.downtime.append((p["station"], p["start"], p["end"]))
        elif event.kind == "RUSH":
            o = self.get(p["release_id"])
            o.rush = True
            if p.get("due_day"):
                o.due_day = p["due_day"]
        elif event.kind == "IGU_DELAY":
            self.get(p["release_id"]).igu_eta_day += p["days"]
        elif event.kind in ("NEW_ORDER", "REMAKE"):
            self.orders.append(p["order"])
        self.ops = self._replan(event)
        self.history.append((event, before_orders, before_ops, before_down))
        return self.compare(before_orders, before_ops, event)

    def undo(self):
        if self.history:
            _, self.orders, self.ops, self.downtime = self.history.pop()

    def get(self, release_id: str) -> Order:
        for o in self.orders:
            if o.release_id.upper() == release_id.upper():
                return o
        raise ValueError(f"Unknown release {release_id}")

    def compare(self, before_orders, before_ops, event) -> pd.DataFrame:
        old = summarize(before_orders, before_ops).set_index("release_id")
        new = summarize(self.orders, self.ops).set_index("release_id")
        rows = []
        for rid, n in new.iterrows():
            was = old.planned_load_day.get(rid)
            slip = None if was is None else int(n.planned_load_day - was)
            if was is None:
                reason = event.kind
            elif slip and slip > 0:
                reason = f"{event.kind}: pushed back"
            elif slip and slip < 0:
                reason = f"{event.kind}: pulled forward"
            else:
                reason = "no change"
            rows.append({"release_id": rid, "project": n.project, "due_day": n.due_day,
                         "load_day_before": was, "load_day_after": n.planned_load_day,
                         "slip_days": slip, "on_time_after": n.on_time, "reason_code": reason})
        return pd.DataFrame(rows)

    # --- capable-to-promise check (does not change the plan)
    def promise(self, order: Order, today: int) -> dict:
        trial = copy.deepcopy(self)
        trial.history = []
        diff = trial.apply(Event("NEW_ORDER", today, "promise check", {"order": order}))
        row = diff[diff.release_id == order.release_id].iloc[0]
        others = diff[(diff.release_id != order.release_id) & (diff.slip_days.fillna(0) > 0)]
        glaze = [op for op in trial.ops if op.release_id == order.release_id and op.station == "GLAZE"]
        limited_by_igu = bool(glaze) and abs(glaze[0].start - order.igu_eta_day * HOURS_PER_DAY) < 1e-6
        return {"load_day": int(row.load_day_after), "requested_day": order.due_day,
                "feasible": int(row.load_day_after) <= order.due_day,
                "limited_by_igu": limited_by_igu, "slipped_releases": others,
                "ops": [op for op in trial.ops if op.release_id == order.release_id]}


# ----------------------------------------------------- plain-language commands
STATIONS = {"SAW", "MACH", "WELD", "CRIMP", "CLEAN", "HW", "GLAZE", "QC"}
FAMILIES = {"PVC_WINDOW", "PVC_DOOR", "ALU_WINDOW"}
NUM = r"(\d+(?:\.\d+)?)"


def parse(text: str, planner: Planner, today: int) -> Event:
    """Turn a short planner command into a validated Event. Raises ValueError."""
    t = text.strip()
    low = t.lower()

    m = re.fullmatch(rf"(\w+)\s+down\s+(?:on\s+)?day\s*(\d+)(?:\s+at\s+{NUM}\s*h)?\s+for\s+{NUM}\s*h(?:ours?)?", low)
    if m:
        st = m.group(1).upper()
        if st not in STATIONS:
            raise ValueError(f"Unknown station '{st}'. Use one of {sorted(STATIONS)}.")
        day, at, dur = int(m.group(2)), float(m.group(3) or 0), float(m.group(4))
        if not 0 <= at < HOURS_PER_DAY or dur <= 0:
            raise ValueError("Start hour must be 0-15 and duration positive.")
        start = (day - 1) * HOURS_PER_DAY + at
        return Event("BREAKDOWN", day, t, {"station": st, "start": start, "end": start + dur})

    m = re.fullmatch(r"rush\s+(\w+)(?:\s+due\s+day\s*(\d+))?", low)
    if m:
        o = planner.get(m.group(1))
        due = int(m.group(2)) if m.group(2) else None
        if due and not is_load_day(due):
            raise ValueError(f"Day {due} is not a container loading day (Tue/Fri).")
        return Event("RUSH", today, t, {"release_id": o.release_id, "due_day": due})

    m = re.fullmatch(r"igu\s+(?:delay\s+)?(\w+)\s+(?:\+|by\s+)?(\d+)\s*days?", low)
    if m:
        o = planner.get(m.group(1))
        return Event("IGU_DELAY", today, t, {"release_id": o.release_id, "days": int(m.group(2))})

    m = re.fullmatch(r"new\s+(\w+)\s+(\d+)\s+units?\s+(double|triple)\s+igu\s+day\s*(\d+)\s+due\s+day\s*(\d+)", low)
    if m:
        fam = m.group(1).upper()
        if fam not in FAMILIES:
            raise ValueError(f"Unknown product family '{fam}'. Use one of {sorted(FAMILIES)}.")
        rid = f"R{len(planner.orders) + 1:02d}"
        order = Order(rid, "New project order", fam, int(m.group(2)), m.group(3).upper(),
                      int(m.group(4)), int(m.group(5)), 2)
        return Event("NEW_ORDER", today, t, {"order": order})

    m = re.fullmatch(r"remake\s+(\w+)\s+(\d+)\s+units?", low)
    if m:
        src = planner.get(m.group(1))
        rid = f"{src.release_id}-RMK{sum(o.release_id.startswith(src.release_id) for o in planner.orders)}"
        # BR-07: remakes need new IGUs (assumed 3 working days) and get top priority
        order = Order(rid, f"Remake for {src.project}", src.family, int(m.group(2)),
                      src.glazing, today + 3, src.due_day, 1, rush=True)
        return Event("REMAKE", today, t, {"order": order})

    raise ValueError("Command not understood. Try: 'WELD down day 3 at 2h for 8h', "
                     "'rush R07', 'igu delay R03 3 days', "
                     "'new PVC_WINDOW 40 units triple igu day 4 due day 10', 'remake R02 6 units'.")
