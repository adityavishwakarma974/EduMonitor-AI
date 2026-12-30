"""EduMonitor AI teacher-facing academic monitoring dashboard."""
from html import escape
from pathlib import Path
from datetime import date, timedelta
import json
import calendar
import sqlite3

import joblib
import pandas as pd
import plotly.express as px
import streamlit as st
from monitoring import service as monitoring
from analytics.display_risk import (DISPLAY_RISK_COLORS, DISPLAY_RISK_ORDER,
                                    SAFE_MARKS_THRESHOLD, display_risk)

ROOT = Path(__file__).resolve().parent
DB = ROOT / "database" / "studentguard.sqlite"
MODEL = ROOT / "models" / "bundle.joblib"
RISK_COLORS = {"High": "#ff7085", "Medium": "#f5b84b", "Low": "#49d6ad"}
PALETTE = ["#c3d0ea", "#9fb3df", "#d6dce8", "#b5a6db"]
px.defaults.color_discrete_sequence = PALETTE

st.set_page_config(page_title="EduMonitor AI", page_icon="🎓", layout="wide")
st.markdown("<style>" + (ROOT / "styles" / "dashboard.css").read_text(encoding="utf-8") +
            "</style>", unsafe_allow_html=True)

ICONS = {
    "students": '<circle cx="9" cy="8" r="3"/><path d="M3 20v-2a6 6 0 0 1 12 0v2M16 5a3 3 0 0 1 0 6M17 14a5 5 0 0 1 4 5"/>',
    "risk": '<path d="M12 3 22 20H2zM12 9v5M12 17h.01"/>',
    "attendance": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M7 3v4M17 3v4M3 10h18M8 15l3 3 5-5"/>',
    "marks": '<path d="M3 20h18M6 16v-5M12 16V5M18 16V8"/>',
    "default": '<circle cx="12" cy="12" r="9"/><path d="M8 12h8M12 8v8"/>',
}
STYLES = {
    "students": ("#b8c9ed", "#303746"), "risk": ("#ff7085", "#462832"),
    "attendance": ("#cad4e4", "#303540"), "marks": ("#a99dc6", "#363141"),
    "default": ("#cad4e4", "#303540"),
    "safe": ("#52d9bd", "#203a34"), "low": ("#72b9ff", "#24384e"),
    "medium": ("#f5b84b", "#3b3225"),
}

def header(title, subtitle):
    st.markdown(
        '<div class="sg-hero"><div class="sg-eyebrow">Academic intelligence</div>'
        f'<h1>{escape(str(title))}</h1><p>{escape(str(subtitle))}</p></div>',
        unsafe_allow_html=True)

def section(title):
    st.markdown(f'<div class="sg-section">{escape(title)}</div>', unsafe_allow_html=True)

def sparkline(values, accent):
    if values is None or len(values) < 2:
        return ""
    low, high = min(values), max(values)
    spread = high - low
    points = [(2 + 60 * i / (len(values) - 1),
               12 if spread == 0 else 21 - 18 * (v - low) / spread)
              for i, v in enumerate(values)]
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    return (f'<svg class="sg-spark" viewBox="0 0 64 25" aria-hidden="true">'
            f'<polyline points="{line}" fill="none" stroke="{accent}" stroke-width="2" '
            'stroke-linecap="round" stroke-linejoin="round"/></svg>')


def overview_hero(view):
    total = len(view)
    labels = DISPLAY_RISK_ORDER
    risk = display_risk(view)
    counts = [int((risk == label).sum()) for label in labels]
    segments = "".join(
        f'<span style="width:{count / total:.3%};background:{DISPLAY_RISK_COLORS[label]}"></span>'
        for label, count in zip(labels, counts) if count
    )
    legend = "".join(
        f'<div class="sg-snapshot-item"><i style="background:{DISPLAY_RISK_COLORS[label]}"></i>'
        f'<span>{label}</span><b>{count:,}</b></div>'
        for label, count in zip(labels, counts)
    )
    departments = int(view["Department"].nunique())
    semesters = int(view["Semester"].nunique())
    st.markdown(
        '<div class="sg-overview"><div class="sg-overview-copy">'
        '<div class="sg-overview-tag">Faculty workspace</div>'
        '<h1>Dashboard overview</h1>'
        '<p>Monitor academic performance and prioritize student follow-ups.</p>'
        '<div class="sg-scope">'
        f'<span><b>{departments}</b> departments</span><span><b>{semesters}</b> semesters</span>'
        '<span>Current selection</span></div></div>'
        '<div class="sg-snapshot"><div class="sg-risk-panel-title">Cohort risk profile</div>'
        f'<div class="sg-snapshot-bar" role="img" aria-label="Risk distribution">{segments}</div>'
        f'<div class="sg-snapshot-legend">{legend}</div></div></div>',
        unsafe_allow_html=True)


def attention_queue(view):
    priority = view[view.Risk != "Low"].sort_values("High_Risk_Probability", ascending=False).head(5)
    if priority.empty:
        st.info("No students currently match the review criteria.")
        return
    colors = {"High": ("#ff8294","#422833","#73414d"),
              "Medium": ("#f5bd5b","#3b3225","#6c5431"),
              "Low": ("#49d6ad","#203a34","#346457")}
    rows = []
    for r in priority.itertuples():
        color, bg, border = colors.get(r.Risk, colors["Low"])
        name = str(r.Student_Name)
        initials = "".join(part[0] for part in name.split()[:2]).upper()
        probability = min(1, max(0, float(r.High_Risk_Probability)))
        rows.append(
            f'<div class="sg-queue-row" style="--badge-color:{color};--badge-bg:{bg};--badge-border:{border}">'
            '<div class="sg-queue-person">'
            f'<div class="sg-queue-avatar">{escape(initials)}</div><div>'
            f'<div class="sg-queue-name">{escape(name)}</div>'
            f'<div class="sg-queue-meta">{escape(str(r.Student_ID))} · {escape(str(r.Department))}</div>'
            '</div></div>'
            f'<span class="sg-badge">{escape(str(r.Risk))} risk</span>'
            '<div class="sg-prob"><div class="sg-prob-track">'
            f'<div class="sg-prob-fill" style="width:{probability:.1%}"></div></div>'
            f'<span>{probability:.0%}</span></div></div>')
    st.markdown(
        '<div class="sg-queue"><div class="sg-queue-head">'
        '<span>Student</span><span>Risk level</span><span>High-risk probability</span></div>'
        + "".join(rows) + '</div>', unsafe_allow_html=True)


def card(label, value, kind="default", note="", series=None):
    accent, tint = STYLES.get(kind, STYLES["default"])
    icon = ICONS.get(kind, ICONS["default"])
    st.markdown(
        f'<div class="sg-card" style="--accent:{accent};--tint:{tint}">'
        f'<div class="sg-card-top"><span class="sg-card-label">{escape(str(label))}</span>'
        f'<span class="sg-icon"><svg viewBox="0 0 24 24" aria-hidden="true">{icon}</svg></span></div>'
        f'<div class="sg-card-value">{escape(str(value))}</div>'
        f'<div class="sg-card-note">{escape(note)}</div>{sparkline(series, accent)}</div>', unsafe_allow_html=True)

def card_row(items):
    for col, item in zip(st.columns(len(items)), items):
        with col:
            card(*item)

def render_chart(fig, **kwargs):
    fig.update_layout(
        template="plotly_dark", paper_bgcolor="#191d25", plot_bgcolor="#191d25",
        font=dict(family="Segoe UI, Arial, sans-serif", color="#ffffff", size=13),
        title=dict(font=dict(color="#ffffff", size=18), x=.04, xanchor="left", y=.96),
        legend=dict(font=dict(color="#c8ced8"), bgcolor="#191d25"),
        hoverlabel=dict(bgcolor="#303a4a", font_color="#ffffff"),
        margin=dict(l=24, r=24, t=60, b=40),
    )
    fig.update_xaxes(gridcolor="#3d485a", linecolor="#5d6b80",
                     tickfont=dict(color="#d2dced"), title_font=dict(color="#edf3fc"), automargin=True)
    fig.update_yaxes(gridcolor="#3d485a", linecolor="#5d6b80",
                     tickfont=dict(color="#d2dced"), title_font=dict(color="#edf3fc"), automargin=True)
    st.plotly_chart(fig, theme=None, config={"displaylogo": False, "responsive": True}, **kwargs)

def tables():
    with sqlite3.connect(DB) as con:
        return {name: pd.read_sql_query(f"SELECT * FROM {name}", con) for name in
                ["Student_Summary", "Attendance", "Assessments", "Interventions",
                 "Teacher_Feedback", "Explanations", "Recommendations"]}

@st.cache_resource
def model():
    return joblib.load(MODEL)

if not DB.exists():
    st.error("Database not found. Run python run.py all in the project folder first.")
    st.stop()
data = tables()
summary = data["Student_Summary"].dropna(subset=["Predicted_Marks"]).copy()
if summary.empty:
    st.warning("No predictions yet. Run python run.py all first.")
    st.stop()

monitoring.sync_alerts()
observations = monitoring.read_table("Monitoring_Observations")
alerts = monitoring.read_table("Monitoring_Alerts")
plans = monitoring.read_table("Teacher_Plans")
if not observations.empty:
    latest = observations.sort_values("Observed_On").drop_duplicates("Student_ID", keep="last")
    for obs in latest.itertuples():
        values = json.loads(obs.Features_JSON)
        for feature in ["Attendance_Percentage", "Internal_Marks", "Quiz_Average"]:
            summary.loc[summary.Student_ID == obs.Student_ID, feature] = values[feature]

st.sidebar.markdown(
    '<div class="sg-brand"><span class="sg-mark"><svg viewBox="0 0 32 32" aria-hidden="true">'
    '<path d="M16 3 28 7v9c0 6-5 10-12 13C9 26 4 22 4 16V7z"/>'
    '<path d="m8 13 8-4 8 4-8 4zM11 15v5c3 3 7 3 10 0v-5"/></svg></span><div>'
    '<div class="sg-brand-name">EduMonitor AI</div>'
    '<div class="sg-brand-sub">Academic analytics</div></div></div>', unsafe_allow_html=True)
page = st.sidebar.radio("Navigation", ["Overview", "Student profile", "Risk insights",
                                      "Improvement plans", "What-if simulator",
                                      "Early warnings", "Model evaluation"])
st.sidebar.divider()
st.sidebar.caption("University demo · Synthetic data")
st.markdown(
    '<div class="sg-workspace-bar"><div><span class="sg-workspace-label">Faculty analytics</span>'
    f'<span class="sg-workspace-divider">/</span><span class="sg-workspace-page">{escape(page)}</span></div>'
    '<span class="sg-data-label"><i></i>Synthetic dataset</span></div>', unsafe_allow_html=True)

if page == "Overview":
    with st.sidebar:
        st.subheader("Filters")
        dept = st.selectbox("Department", ["All"] + sorted(summary.Department.unique().tolist()))
        semester = st.selectbox("Semester", ["All"] + sorted(summary.Semester.unique().tolist()))
        section_filter = st.selectbox("Section", ["All"] + sorted(summary.Section.unique().tolist()))
    view = summary.copy()
    for col, value in [("Department", dept), ("Semester", semester), ("Section", section_filter)]:
        if value != "All":
            view = view[view[col] == value]
    if view.empty:
        st.info("No students match these filters.")
        st.stop()
    overview_hero(view)
    st.caption(f"Safe = model Low risk with estimated marks of {SAFE_MARKS_THRESHOLD:g} or above. "
               "Other model Low-risk students are shown as Low. Risk estimates are not guarantees.")
    section("Student risk counts")
    risk_groups = display_risk(view)
    card_row([
        ("Safe students", f"{int((risk_groups == 'Safe').sum()):,}", "safe", "Safe group"),
        ("Low risk", f"{int((risk_groups == 'Low').sum()):,}", "low", "Low-risk group"),
        ("Medium risk", f"{int((risk_groups == 'Medium').sum()):,}", "medium", "Medium-risk group"),
        ("High risk", f"{int((risk_groups == 'High').sum()):,}", "risk", "High-risk group"),
    ])
    section("Key indicators")
    department_counts = view.groupby("Department").size().astype(float).tolist()
    department_risk = view.assign(High=(view.Risk == "High").astype(int)).groupby("Department").High.sum().astype(float).tolist()
    department_marks = view.groupby("Department").Predicted_Marks.mean().tolist()
    monthly = data["Attendance"][data["Attendance"].Student_ID.isin(view.Student_ID)].groupby("Month").Attendance_Percentage.mean().tolist()
    card_row([
        ("Students", f"{len(view):,}", "students", "By department", department_counts),
        ("High risk", int((view.Risk == "High").sum()), "risk", "By department", department_risk),
        ("Avg attendance", f"{view.Attendance_Percentage.mean():.1f}%", "attendance", "Monthly trend", monthly),
        ("Average marks", f"{view.Predicted_Marks.mean():.1f}/100", "marks", "Mean model estimate", department_marks),
    ])
    section("Performance overview")
    left, right = st.columns([1.6, 1])
    with left:
        chart_view = view.assign(Risk_display=display_risk(view))
        scatter = px.scatter(chart_view, x="Attendance_Percentage", y="Predicted_Marks",
                             color="Risk_display", color_discrete_map=DISPLAY_RISK_COLORS,
                             category_orders={"Risk_display": list(DISPLAY_RISK_ORDER)},
                             labels={"Risk_display": "Risk group"},
                             title="Attendance and predicted marks", hover_data=["Student_ID"])
        scatter.update_traces(marker=dict(size=8, opacity=.72, line=dict(width=.5, color="#191d25")))
        render_chart(scatter, width="stretch")
    with right:
        distribution = px.pie(chart_view, names="Risk_display", hole=.70, color="Risk_display",
                              color_discrete_map=DISPLAY_RISK_COLORS,
                              category_orders={"Risk_display": list(DISPLAY_RISK_ORDER)}, title="Risk distribution")
        distribution.update_traces(textinfo="percent", textfont_color="#10141c",
                                   marker_line_color="#191d25", marker_line_width=2)
        distribution.update_layout(legend=dict(orientation="h", x=.5, xanchor="center", y=-.12))
        distribution.add_annotation(text=f"<b>{len(view):,}</b><br>Students", x=.5, y=.5,
                                    showarrow=False, font=dict(color="#ffffff", size=15))
        render_chart(distribution, width="stretch")
    section("Students requiring attention")
    st.caption("Top review candidates · bars show estimated high-risk probability")
    attention_queue(view)
    with st.expander("View full student list"):
        st.dataframe(view[view.Risk != "Low"].sort_values("High_Risk_Probability", ascending=False)
                     [["Student_ID","Student_Name","Department","Risk","Predicted_Marks","High_Risk_Probability"]],
                     width="stretch", hide_index=True)
    st.caption("Open Early warnings to review and resolve alerts.")
elif page == "Early warnings":
    header("Early warnings", "Review academic signals and record follow-up decisions.")
    active = alerts[alerts.Status.isin(["New", "Reviewed"])].copy()
    card_row([("New alerts", int((active.Status == "New").sum()), "risk", "Awaiting review"),
              ("Reviewed", int((active.Status == "Reviewed").sum()), "students", "Awaiting resolution"),
              ("High priority", int((active.Priority == "High").sum()), "risk", "Open alerts")])
    section("Teacher action queue")
    if active.empty:
        st.info("No open alerts.")
    else:
        active["Order"] = active.Priority.map({"High": 0, "Review": 1})
        active = active.sort_values(["Order", "Created_At"])
        st.dataframe(active[["Student_ID","Priority","Reason","Status","Created_At"]],
                     hide_index=True, width="stretch")
        aid = st.selectbox("Select alert", active.Alert_ID.tolist(),
            format_func=lambda x: f"#{x} · {active.loc[active.Alert_ID == x, 'Student_ID'].iloc[0]}")
        a, b = st.columns(2)
        if a.button("Mark reviewed"):
            monitoring.update_alert(aid, "Reviewed")
            st.rerun()
        if b.button("Resolve alert"):
            monitoring.update_alert(aid, "Resolved")
            st.rerun()
    st.caption("Alerts support teacher review. Academic indicators and model estimates can be wrong.")
elif page == "Model evaluation":
    header("Model evaluation", "Inspect validation results and held-out synthetic performance.")
    metrics_file = ROOT / "reports" / "model_metrics.json"
    if not metrics_file.exists():
        st.info("Run python run.py train to create evaluation results.")
    else:
        metrics = json.loads(metrics_file.read_text(encoding="utf-8"))
        selection = metrics["selection"]
        st.write("Selected models", selection["regression"], "·", selection["classification"])
        st.dataframe(pd.DataFrame(metrics["regression"]).T, width="stretch")
        st.dataframe(pd.DataFrame(metrics["classification"]).T, width="stretch")
        if "holdout" in metrics:
            h = metrics["holdout"]
            section("Held-out results")
            card_row([("Marks MAE", f"{h['regression']['mae']:.2f}", "marks", "Marks out of 100"),
                      ("High-risk recall", f"{h['tuned_risk']['high_risk_recall']:.1%}", "risk", "Threshold policy"),
                      ("High-risk precision", f"{h['tuned_risk']['high_risk_precision']:.1%}", "default", "Threshold policy")])
            st.write("High-risk threshold", selection["high_risk_threshold"])
            st.write("Previous marks baseline MAE", round(h["previous_marks_baseline_mae"], 2))
            for title, key in [("Default decision", "default_risk"), ("Threshold decision", "tuned_risk")]:
                section(title)
                m = h[key]
                st.dataframe(pd.DataFrame(m["confusion_matrix"], index=m["labels"], columns=m["labels"]))
                st.caption("Rows are actual classes. Columns are predicted classes.")
            st.caption(f"Test students: {metrics['evaluation']['test_count']}. Synthetic student holdout; results do not establish real-world accuracy.")
        else:
            st.info("Retrain to generate threshold and baseline comparisons.")
else:
    sid = st.sidebar.selectbox("Select student", summary.Student_ID.tolist(),
        format_func=lambda x: f"{x} · {summary.loc[summary.Student_ID == x, 'Student_Name'].iloc[0]}")
    student = summary.loc[summary.Student_ID == sid].iloc[0]
    pid = student.Prediction_ID
    if page == "Student profile":
        header("Student profile", f"{student.Student_Name} · {student.Course} · Semester {student.Semester}")
        card_row([
            ("Attendance", f"{student.Attendance_Percentage:.1f}%", "attendance", "Current average"),
            ("Internal marks", f"{student.Internal_Marks:.1f}", "marks", "Out of 100"),
            ("Average marks", f"{student.Predicted_Marks:.1f}", "marks", "Model estimate"),
            ("Risk", student.Risk, "risk" if student.Risk == "High" else "default", "Predicted category"),
        ])
        a = data["Attendance"].query("Student_ID == @sid").sort_values("Month")
        m = data["Assessments"].query("Student_ID == @sid")
        section("Academic performance")
        # The synthetic dataset stores months as 1–4, mapped to Jan–Apr for display.
        a = a.assign(Month_name=a.Month.map(lambda n: calendar.month_abbr[int(n)]))
        attendance_fig = px.line(a, x="Month_name", y="Attendance_Percentage", markers=True,
                                 range_y=[0,100], title="Monthly attendance",
                                 labels={"Month_name": "Month", "Attendance_Percentage": "Attendance (%)"})
        attendance_fig.update_xaxes(type="category", categoryorder="array", categoryarray=a.Month_name.tolist())
        render_chart(attendance_fig, width="stretch")
        assessment_fig = px.bar(m, x="Subject", y=["Internal_Marks","Assignment_Score","Practical_Marks"],
                                range_y=[0,100], barmode="group", title="Subject assessments",
                                color_discrete_map={"Internal_Marks":"#48a9ff", "Assignment_Score":"#f6b94b",
                                                    "Practical_Marks":"#38d6a0"},
                                labels={"variable":"Assessment", "value":"Marks"})
        assessment_fig.for_each_trace(lambda t: t.update(name={"Internal_Marks":"Internal", "Assignment_Score":"Assignment",
                                                                "Practical_Marks":"Practical"}.get(t.name,t.name)))
        render_chart(assessment_fig, width="stretch")
        section("Assessment records")
        st.dataframe(m, width="stretch", hide_index=True)
        section("Progress tracking")
        history = observations[observations.Student_ID == sid].sort_values("Observed_On")
        if history.empty:
            st.caption("No dated teacher follow-ups yet. Add one below to update the prediction.")
        else:
            points = []
            for obs in history.itertuples():
                values = json.loads(obs.Features_JSON)
                points.append({"Date": obs.Observed_On, "Attendance": values["Attendance_Percentage"],
                               "Internal marks": values["Internal_Marks"], "Quiz": values["Quiz_Average"]})
            timeline = pd.DataFrame(points)
            timeline["Date"] = pd.to_datetime(timeline["Date"])
            progress_fig = px.line(timeline, x="Date", y=["Attendance","Internal marks","Quiz"],
                                   markers=True, range_y=[0,100], title="Recorded follow-ups")
            progress_fig.update_xaxes(tickformat="%d %b %Y", hoverformat="%d %b %Y", type="date")
            render_chart(progress_fig, width="stretch")
            timeline["Date"] = timeline["Date"].dt.strftime("%d %b %Y")
            st.dataframe(timeline, hide_index=True, width="stretch")
        section("Before vs After Improvement")
        comparison = monitoring.improvement_comparison(sid)
        if comparison is None:
            st.info("Save a dated follow-up to compare attendance, risk and estimated marks with the original baseline.")
        else:
            c = comparison
            st.caption(f"Original baseline compared with latest follow-up · {c['date']}")
            st.dataframe(pd.DataFrame([
                {"Metric":"Attendance", "Before":f"{c['before_attendance']:.1f}%",
                 "After":f"{c['after_attendance']:.1f}%", "Change":f"{c['after_attendance']-c['before_attendance']:+.1f} pp"},
                {"Metric":"Risk category", "Before":c['before_risk'], "After":c['after_risk'],
                 "Change": "Unchanged" if c['before_risk'] == c['after_risk'] else "Changed"},
                {"Metric":"Predicted marks", "Before":f"{c['before_marks']:.1f}",
                 "After":f"{c['after_marks']:.1f}", "Change":f"{c['after_marks']-c['before_marks']:+.1f}"},
            ]), hide_index=True, width="stretch")
        with st.form("record_followup"):
            st.subheader("Record academic follow-up")
            observed = st.date_input("Observation date", value=date.today(), max_value=date.today())
            att = st.number_input("Current attendance (%)", 0.0, 100.0, float(student.Attendance_Percentage))
            marks = st.number_input("Current internal marks", 0.0, 100.0, float(student.Internal_Marks))
            quiz = st.number_input("Current quiz average", 0.0, 100.0, float(student.Quiz_Average))
            submitted = st.form_submit_button("Save and update prediction")
        if submitted:
            try:
                monitoring.record_observation(sid, observed, att, marks, quiz)
                st.success("Follow-up saved and prediction updated.")
                st.rerun()
            except (ValueError, KeyError) as exc:
                st.error(str(exc))
    elif page == "Risk insights":
        header("AI risk insights", "Explore the model factors behind this synthetic student's prediction.")
        card_row([("High-risk probability", f"{student.High_Risk_Probability:.1%}", "risk", "Model estimate"),
                  ("Average marks", f"{student.Predicted_Marks:.1f}", "marks", "Model estimate · out of 100"),
                  ("Risk category", student.Risk, "default", "Predicted category")])
        section("Prediction explanations")
        e = data["Explanations"].query("Prediction_ID == @pid").copy().sort_values("High_Risk_Impact")
        if not e.empty:
            baseline = float(student.High_Risk_Probability - e.High_Risk_Impact.sum())
            st.write(f"SHAP reference probability: {baseline:.1%}. "
                     "Positive contributions increase the model's high-risk estimate.")
            top = e.iloc[e.High_Risk_Impact.abs().argsort()[::-1][:3]]
            st.caption("Largest influences: " + ", ".join(
                f"{r.Feature.replace('_', ' ')} ({r.High_Risk_Impact * 100:+.1f} percentage points)"
                for r in top.itertuples()))
        render_chart(px.bar(e, x="High_Risk_Impact", y="Feature", orientation="h",
                            color="High_Risk_Impact", color_continuous_midpoint=0,
                            color_continuous_scale=["#49d6ad","#242832","#ff7085"],
                            title="Feature impact on high-risk probability"), width="stretch")
        render_chart(px.bar(e, x="Marks_Impact", y="Feature", orientation="h",
                            title="Feature impact on predicted marks"), width="stretch")
        st.caption("SHAP values describe model associations relative to a background sample. They do not establish causation.")
    elif page == "Improvement plans":
        header("Improvement plans", "Academic recommendations and follow-up for the selected student.")
        section("Recommended actions")
        rec = data["Recommendations"].query("Prediction_ID == @pid")
        for r in rec.itertuples():
            st.markdown(f'<div class="sg-plan"><strong>{escape(str(r.Reason))}</strong>'
                        f'<p>{escape(str(r.Recommendation))}</p></div>', unsafe_allow_html=True)
        section("Teacher action plans")
        with st.form("new_plan"):
            action = st.text_area("Action", value=str(rec.iloc[0].Recommendation) if not rec.empty else "")
            target = st.text_input("Measurable target", placeholder="e.g. Complete two practice quizzes")
            start = st.date_input("Start date", value=date.today())
            review = st.date_input("Review date", value=date.today() + timedelta(days=14))
            create = st.form_submit_button("Save plan")
        if create:
            try:
                monitoring.add_plan(sid, action, target, start, review, float(student.Internal_Marks))
                st.rerun()
            except ValueError as exc:
                st.error(str(exc))
        mine = plans[plans.Student_ID == sid]
        if not mine.empty:
            st.dataframe(mine, hide_index=True, width="stretch")
            plan_id = st.selectbox("Plan to update", mine.Plan_ID.tolist())
            selected = mine.loc[mine.Plan_ID == plan_id].iloc[0]
            with st.form("update_plan"):
                statuses = ["Planned","In progress","Completed"]
                status = st.selectbox("Status", statuses, index=statuses.index(selected.Status))
                after = st.number_input("Follow-up marks", 0.0, 100.0, float(student.Internal_Marks))
                outcome = st.text_area("Outcome notes")
                update = st.form_submit_button("Save review")
            if update:
                monitoring.update_plan(plan_id, status, after, outcome)
                st.rerun()
        else:
            st.caption("No teacher-created plans yet.")
        section("Intervention history")
        st.dataframe(data["Interventions"].query("Student_ID == @sid"), width="stretch", hide_index=True)
        section("Teacher feedback")
        st.dataframe(data["Teacher_Feedback"].query("Student_ID == @sid"), width="stretch", hide_index=True)
    else:
        header("What-if simulator", "Explore hypothetical academic inputs and their model estimates.")
        if not MODEL.exists():
            st.warning("Train a model with python run.py all first.")
            st.stop()
        from analytics.tools import simulate
        section("Scenario inputs")
        attendance = st.slider("Hypothetical attendance (%)", 0, 100, int(round(student.Attendance_Percentage)))
        internal = st.slider("Hypothetical internal marks", 0, 100, int(round(student.Internal_Marks)))
        row = student.copy()
        attendance_rows = data["Attendance"].query("Student_ID == @sid").sort_values("Month")
        row["Attendance_Change"] = (float(attendance_rows.Attendance_Percentage.iloc[-1] -
                                          attendance_rows.Attendance_Percentage.iloc[0])
                                    if len(attendance_rows) else 0.0)
        student_observations = observations[observations.Student_ID == sid].sort_values("Observed_On")
        if not student_observations.empty:
            row["Attendance_Change"] = json.loads(student_observations.iloc[-1].Features_JSON)["Attendance_Change"]
        try:
            result = simulate(model(), row, {"Attendance_Percentage": attendance, "Internal_Marks": internal})
            section("Simulated results")
            card_row([
                ("Current marks", f"{student.Predicted_Marks:.1f}", "marks", "Current model estimate"),
                ("Simulated marks", f"{result['simulated_marks']:.1f}", "marks", "Out of 100"),
                ("Simulated risk", result["simulated_risk"], "default", "Scenario category"),
                ("High-risk probability", f"{result['simulated_high_risk_probability']:.1%}", "risk", "Scenario estimate"),
            ])
            st.write(f"Estimated change: {result['simulated_marks'] - student.Predicted_Marks:+.1f} marks")
        except Exception as exc:
            st.error(f"Model could not run: {exc}")
        st.caption("This is a model simulation. Changing an input does not guarantee an academic outcome.")
