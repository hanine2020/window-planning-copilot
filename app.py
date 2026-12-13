"""NorthPane Windows (fictional) - Production Planning Copilot.
Run with:  streamlit run app.py
"""
import pandas as pd
import plotly.express as px
import streamlit as st

from planner import (HOURS_PER_DAY, Order, Planner, day_to_date, is_load_day, kpis,
                     load_data, parse, summarize, to_datetime)

st.set_page_config(page_title="Window Planning Copilot", page_icon="🪟", layout="wide")

DISCLAIMER = ("Independent portfolio exercise. NorthPane Windows is fictional and all data is "
              "synthetic. Not based on any real company's systems, data or processes.")
REPO = "https://github.com/YOUR-USERNAME/window-planning-copilot"


@st.cache_data
def data():
    return load_data()


orders, routing, stations = data()
if "planner" not in st.session_state:
    st.session_state.planner = Planner(orders, routing)
    st.session_state.log = []
p: Planner = st.session_state.planner


# ------------------------------------------------------------------ helpers
def gantt(ops, highlight=None, height=430):
    df = pd.DataFrame([{
        "Station": op.station, "Release": op.release_id,
        "Start": to_datetime(op.start), "Finish": to_datetime(op.end),
        "Hours": round(op.end - op.start, 1)} for op in ops])
    order_ = ["SAW", "MACH", "WELD", "CRIMP", "CLEAN", "HW", "GLAZE", "QC"]
    fig = px.timeline(df, x_start="Start", x_end="Finish", y="Station", color="Release",
                      hover_data=["Hours"], category_orders={"Station": order_})
    for st_, s, e in p.downtime:
        fig.add_vrect(x0=to_datetime(s), x1=to_datetime(e), fillcolor="red", opacity=0.12,
                      line_width=0, annotation_text=f"{st_} down", annotation_position="top left")
    fig.update_yaxes(autorange="reversed")
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=30, b=10), legend_title_text="")
    return fig


def kpi_row(k):
    c = st.columns(4)
    c[0].metric("Releases on time", f"{k['on_time_pct']}%")
    c[1].metric("Late releases", k["late_releases"])
    c[2].metric("Total days late", k["total_days_late"])
    c[3].metric("Bottleneck", f"{k['bottleneck']} ({k['bottleneck_util_pct']}%)")


def plan_table(df):
    out = df.copy()
    out["due"] = out.due_day.map(day_to_date)
    out["planned load"] = out.planned_load_day.map(day_to_date)
    out["status"] = out.on_time.map({True: "✅ on time", False: "⚠️ at risk"})
    return out[["release_id", "project", "family", "units", "glazing", "igu_eta_day",
                "due", "planned load", "days_late", "status"]]


# ------------------------------------------------------------------ sidebar
st.sidebar.title("🪟 Window Planning Copilot")
page = st.sidebar.radio("Page", ["Overview", "Planner", "Promise check", "As-is vs to-be", "About & method"])
today = st.sidebar.slider("Today is working day", 1, 10, 2,
                          help="Work that started before today is frozen (BR-06).")
st.sidebar.caption(f"Working day {today} = {day_to_date(today)}")
st.sidebar.divider()
st.sidebar.caption(DISCLAIMER)
st.sidebar.markdown(f"[Requirements & analysis docs]({REPO}/tree/main/docs)")

# ------------------------------------------------------------------ pages
if page == "Overview":
    st.title("Capacity-aware production planning for a made-to-order window factory")
    st.info(DISCLAIMER)
    st.markdown("""
**Business problem.** Project managers promise container loading dates to North American customers
using fixed lead times. The plan lives in a spreadsheet that does not see three things that happen every week:

1. **Insulated glass units (IGUs) arrive late**, so glazing waits and finished frames pile up.
2. **Rush orders** jump the queue at the bottleneck and other releases slip without anyone telling their project manager.
3. **Machines break down** (welder, saw, glazing line) and planners re-plan by hand for hours.

**What this prototype shows.** One plan that respects station capacity, IGU arrival dates and the
Tuesday/Friday container schedule, and that answers in seconds: *"What happens if…?"* and *"Can we ship this by…?"*
""")
    st.subheader("Current plan")
    kpi_row(kpis(p.orders, p.ops))
    st.plotly_chart(gantt(p.ops), width="stretch")
    st.dataframe(plan_table(summarize(p.orders, p.ops)), hide_index=True, width="stretch")

elif page == "Planner":
    st.title("Planner: describe what happened, see the new plan")
    st.caption("Type a shop-floor event. The copilot validates it, re-plans (keeping started work frozen) "
               "and explains which releases moved and why.")
    examples = ["WELD down day 2 at 4h for 12h", "igu delay R02 3 days", "rush R07 due day 7",
                "remake R01 10 units", "new PVC_WINDOW 40 units triple igu day 4 due day 10"]
    cols = st.columns(len(examples))
    clicked = None
    for c, ex in zip(cols, examples):
        if c.button(ex, width="stretch"):
            clicked = ex
    cmd = st.chat_input("e.g. GLAZE down day 3 at 0h for 16h") or clicked
    if cmd:
        try:
            event = parse(cmd, p, today)
            diff = p.apply(event)
            st.session_state.log.append((today, cmd, diff))
            st.success(f"Applied: {event.kind} - {cmd}")
        except ValueError as err:
            st.error(str(err))
    b1, b2, _ = st.columns([1, 1, 6])
    if b1.button("↩ Undo"):
        p.undo()
        if st.session_state.log:
            st.session_state.log.pop()
    if b2.button("⟲ Reset"):
        p.reset()
        st.session_state.log = []

    kpi_row(kpis(p.orders, p.ops))
    st.plotly_chart(gantt(p.ops), width="stretch")
    if st.session_state.log:
        day, cmd, diff = st.session_state.log[-1]
        st.subheader(f"What changed after: “{cmd}”")
        moved = diff[diff.reason_code != "no change"].copy()
        if moved.empty:
            st.write("No release changed its loading date.")
        else:
            moved["load before"] = moved.load_day_before.map(lambda d: day_to_date(int(d)) if pd.notna(d) else "new")
            moved["load after"] = moved.load_day_after.map(day_to_date)
            moved["due"] = moved.due_day.map(day_to_date)
            st.dataframe(moved[["release_id", "project", "due", "load before", "load after",
                                "slip_days", "on_time_after", "reason_code"]],
                         hide_index=True, width="stretch")
            late = moved[~moved.on_time_after]
            if not late.empty:
                st.warning("Notify project managers of: " + ", ".join(late.release_id))
        with st.expander("Event log"):
            for d, c, _ in st.session_state.log:
                st.write(f"Day {d}: {c}")
    st.subheader("All releases")
    st.dataframe(plan_table(summarize(p.orders, p.ops)), hide_index=True, width="stretch")

elif page == "Promise check":
    st.title("Promise check: can we load this order by the requested date?")
    st.caption("Capable-to-promise check. It tests the order against capacity and IGU dates "
               "without changing the live plan.")
    c1, c2, c3 = st.columns(3)
    fam = c1.selectbox("Product family", ["PVC_WINDOW", "PVC_DOOR", "ALU_WINDOW"])
    units = c1.number_input("Units", 1, 300, 40)
    glazing = c2.selectbox("Glazing", ["DOUBLE", "TRIPLE"])
    igu = c2.number_input("IGU arrival (working day)", 1, 20, 4)
    load_days = [d for d in range(today + 1, 21) if is_load_day(d)]
    due = c3.selectbox("Requested loading day", load_days, index=min(2, len(load_days) - 1),
                       format_func=lambda d: f"Day {d} - {day_to_date(d)}")
    if st.button("Check promise", type="primary"):
        res = p.promise(Order("NEW", "Promise check", fam, int(units), glazing, int(igu), int(due)), today)
        if res["feasible"]:
            st.success(f"✅ Yes. Earliest loading day: **{day_to_date(res['load_day'])}** (day {res['load_day']}).")
        else:
            st.error(f"❌ Not by {day_to_date(due)}. Earliest realistic loading day: "
                     f"**{day_to_date(res['load_day'])}** (day {res['load_day']}).")
        if res["limited_by_igu"]:
            st.info("Limiting factor: glazing has to wait for the IGU delivery. Ask purchasing whether the glass can come earlier.")
        if not res["slipped_releases"].empty:
            st.warning("Accepting this order would delay: " + ", ".join(res["slipped_releases"].release_id))
        else:
            st.write("No existing release would be delayed.")

elif page == "As-is vs to-be":
    st.title("As-is spreadsheet rule vs to-be capacity-aware rule")
    a, b = Planner(orders, routing, rule="FIFO"), Planner(orders, routing, rule="EDD")
    ka, kb = kpis(a.orders, a.ops), kpis(b.orders, b.ops)
    st.markdown("**As-is:** orders are planned first come, first served. **To-be:** rush first, then "
                "earliest promised loading date, then customer priority, with IGU dates as a hard constraint.")
    comp = pd.DataFrame({"As-is (FIFO)": ka, "To-be (due-date first)": kb}).loc[
        ["on_time_pct", "late_releases", "total_days_late", "bottleneck_util_pct"]]
    comp.index = ["Releases on time (%)", "Late releases", "Total days late", "Bottleneck utilisation (%)"]
    st.dataframe(comp, width="stretch")
    st.caption("Same synthetic order book and the same capacity: only the planning rule changes. "
               "This is why the MVP starts with a planning rule and IGU constraint, not a new optimiser.")

else:
    st.title("About & method")
    st.markdown(f"""
- **Model:** each release follows its product routing (saw → machining → weld/crimp → clean → hardware → glazing → QC).
  Each station is one resource working 16 h/day, Monday–Friday.
- **Scheduling:** a transparent serial scheduler places each operation at the earliest free slot
  (planners can follow the logic; no black box).
- **Business rules:** glazing waits for IGUs (BR-02), triple glazing takes 25% longer (BR-03),
  containers load on Tuesday and Friday (BR-05), started work is frozen when re-planning (BR-06),
  remakes get top priority and new IGUs (BR-07).
- **Limitations:** synthetic data, deterministic times, one machine per station, no setup times.
- **Docs:** problem statement, stakeholders, process maps, user stories, business rules, exceptions,
  data flows, options analysis, UAT and AI log are in the [docs folder]({REPO}/tree/main/docs).
""")
    st.caption(DISCLAIMER)
