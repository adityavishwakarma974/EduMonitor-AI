"""StudentGuard AI academic analytics dashboard for synthetic data."""
from html import escape
from pathlib import Path
import sqlite3

import joblib
import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parent
DB = ROOT / "database" / "studentguard.sqlite"
MODEL = ROOT / "models" / "bundle.joblib"
RISK_COLORS = {"High": "#b4233c", "Medium": "#995b00", "Low": "#147d64"}
PALETTE = ["#087f8c", "#7054c4", "#3867d6", "#d17b25"]
px.defaults.color_discrete_sequence = PALETTE

st.set_page_config(page_title="StudentGuard AI", page_icon="🎓", layout="wide")
st.markdown("""
<style>
:root {
  --ink:#162b43; --muted:#50657b; --paper:#f2f6fa; --line:#d8e3ed;
  --teal:#087f8c; --violet:#7054c4; --blue:#3867d6; --navy:#10263e;
}
.stApp, [data-testid="stAppViewContainer"] { background:var(--paper); color:var(--ink); }
.block-container { max-width:1500px; padding-top:2rem; padding-bottom:3rem; }
[data-testid="stMarkdownContainer"] p, [data-testid="stCaptionContainer"],
[data-testid="stAppViewContainer"] h1, [data-testid="stAppViewContainer"] h2,
[data-testid="stAppViewContainer"] h3 { color:var(--ink); }
[data-testid="stSidebar"], [data-testid="stSidebarContent"] {
  background:linear-gradient(165deg,#10263e 0%,#17334d 65%,#174b53 100%);
}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] *,
[data-testid="stSidebar"] [data-testid="stCaptionContainer"],
[data-testid="stSidebar"] label, [data-testid="stSidebar"] label * { color:#eef6ff !important; }
[data-testid="stSidebar"] [role="radiogroup"] { gap:5px; }
[data-testid="stSidebar"] [role="radiogroup"] label {
  padding:9px 12px; border:1px solid transparent; border-radius:10px;
}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
  background:#23566a; border-color:#4b8293; font-weight:700;
}
[data-testid="stSidebar"] [data-baseweb="select"] > div { background:#fff !important; border-color:#9eb4c8 !important; }
[data-testid="stSidebar"] [data-baseweb="select"] *,
[data-baseweb="popover"] [role="listbox"] * { color:var(--ink) !important; }
.sg-brand { display:flex; align-items:center; gap:12px; margin:4px 0 24px; }
.sg-mark {
  display:grid; place-items:center; width:44px; height:44px; flex:none;
  border-radius:13px; background:linear-gradient(135deg,#41d4c2,#4b96e9);
  color:#10263e !important; font-weight:900; font-size:19px; letter-spacing:-1px;
}
.sg-brand-name { font-size:21px; font-weight:750; line-height:1.2; color:#fff !important; }
.sg-brand-sub { font-size:12px; color:#a9c5d9 !important; margin-top:3px; }
.sg-hero {
  position:relative; overflow:hidden; isolation:isolate; padding:29px 32px;
  border-radius:20px; margin:0 0 15px;
  background:linear-gradient(115deg,#10263e 0%,#174b62 57%,#276f77 100%);
  box-shadow:0 8px 24px rgba(16,38,62,.14);
}
.sg-hero::after, .sg-hero::before {
  content:""; position:absolute; z-index:-1; border-radius:50%; pointer-events:none;
  border:1px solid rgba(163,240,226,.25);
}
.sg-hero::after { width:240px; height:240px; right:4%; top:-115px; box-shadow:0 0 0 22px rgba(150,234,222,.05),0 0 0 45px rgba(150,234,222,.04); }
.sg-hero::before { width:140px; height:140px; right:19%; bottom:-110px; }
.sg-eyebrow { font-size:11px; font-weight:750; letter-spacing:.16em; text-transform:uppercase; }
.sg-hero .sg-eyebrow { color:#92e6d8 !important; margin-bottom:9px; }
.sg-hero h1 { color:#fff !important; font-size:clamp(26px,3vw,39px); line-height:1.15; margin:0 !important; letter-spacing:-.035em; }
.sg-hero p { color:#e0f1f4 !important; font-size:16px; margin:8px 0 0 !important; max-width:75%; }
.sg-card {
  min-height:132px; border:1px solid var(--line); background:#fff; border-radius:16px;
  padding:16px 17px 14px; box-shadow:0 3px 10px rgba(22,43,67,.055);
  border-top:3px solid var(--accent); margin-bottom:4px;
}
.sg-card-top { display:flex; justify-content:space-between; align-items:center; gap:8px; }
.sg-card-label { color:var(--muted) !important; font-size:13px; font-weight:650; }
.sg-icon { display:grid; place-items:center; width:30px; height:30px; border-radius:9px; background:var(--tint); color:var(--accent) !important; }
.sg-icon svg { width:17px; height:17px; fill:none; stroke:currentColor; stroke-width:1.8; stroke-linecap:round; stroke-linejoin:round; }
.sg-card-value { font-size:clamp(23px,2.5vw,36px); font-weight:750; line-height:1.2; letter-spacing:-.04em; color:var(--ink) !important; margin-top:7px; }
.sg-card-note { color:var(--muted) !important; font-size:12px; margin-top:5px; }
.sg-section { display:flex; align-items:center; gap:10px; margin:17px 0 9px; color:var(--ink); font-size:20px; font-weight:700; letter-spacing:-.025em; }
.sg-section::before { content:""; width:4px; height:21px; border-radius:4px; background:var(--teal); }
.sg-plan { background:#fff; border:1px solid var(--line); border-left:4px solid var(--teal); border-radius:12px; padding:14px 18px; margin:4px 0 10px; }
.sg-plan strong { color:var(--ink) !important; font-size:16px; }
.sg-plan p { color:var(--muted) !important; margin:5px 0 0 !important; }
[data-testid="stPlotlyChart"] { border:1px solid var(--line); border-radius:16px; overflow:hidden; background:white; box-shadow:0 3px 10px rgba(22,43,67,.045); }
[data-testid="stDataFrame"] { border:1px solid var(--line); border-radius:12px; overflow:hidden; }
@media (max-width:700px) {
  .block-container { padding-left:1rem; padding-right:1rem; }
  .sg-hero { padding:21px; } .sg-hero p { max-width:100%; }
  .sg-card { min-height:105px; }
}
</style>
""", unsafe_allow_html=True)

ICONS = {
    "students": '<circle cx="9" cy="8" r="3"/><path d="M3 20v-2a6 6 0 0 1 12 0v2M16 5a3 3 0 0 1 0 6M17 14a5 5 0 0 1 4 5"/>',
    "risk": '<path d="M12 3 22 20H2zM12 9v5M12 17h.01"/>',
    "attendance": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M7 3v4M17 3v4M3 10h18M8 15l3 3 5-5"/>',
    "marks": '<path d="M3 20h18M6 16v-5M12 16V5M18 16V8"/>',
    "default": '<circle cx="12" cy="12" r="9"/><path d="M8 12h8M12 8v8"/>',
}
STYLES = {
    "students": ("#3867d6", "#e7efff"), "risk": ("#b4233c", "#fde8ed"),
    "attendance": ("#087f8c", "#dff5f2"), "marks": ("#7054c4", "#eee9ff"),
    "default": ("#087f8c", "#dff5f2"),
}

def header(title, subtitle):
    st.markdown(
        '<div class="sg-hero"><div class="sg-eyebrow">Academic intelligence</div>'
        f'<h1>{escape(str(title))}</h1><p>{escape(str(subtitle))}</p></div>',
        unsafe_allow_html=True)

def section(title):
    st.markdown(f'<div class="sg-section">{escape(title)}</div>', unsafe_allow_html=True)

def card(label, value, kind="default", note=""):
    accent, tint = STYLES.get(kind, STYLES["default"])
    icon = ICONS.get(kind, ICONS["default"])
    st.markdown(
        f'<div class="sg-card" style="--accent:{accent};--tint:{tint}">'
        f'<div class="sg-card-top"><span class="sg-card-label">{escape(str(label))}</span>'
        f'<span class="sg-icon"><svg viewBox="0 0 24 24" aria-hidden="true">{icon}</svg></span></div>'
        f'<div class="sg-card-value">{escape(str(value))}</div>'
        f'<div class="sg-card-note">{escape(note)}</div></div>', unsafe_allow_html=True)

def card_row(items):
    for col, item in zip(st.columns(len(items)), items):
        with col:
            card(*item)

def render_chart(fig, **kwargs):
    fig.update_layout(
        template="plotly_white", paper_bgcolor="#ffffff", plot_bgcolor="#ffffff",
        font=dict(family="Arial, sans-serif", color="#162b43", size=13),
        title_font=dict(color="#162b43", size=19),
        legend=dict(font=dict(color="#344d65"), bgcolor="#ffffff"),
        hoverlabel=dict(bgcolor="#ffffff", font_color="#162b43"),
        margin=dict(l=24, r=24, t=60, b=40),
    )
    fig.update_xaxes(gridcolor="#e4ebf2", linecolor="#c5d2df",
                     tickfont=dict(color="#50657b"), title_font=dict(color="#344d65"), automargin=True)
    fig.update_yaxes(gridcolor="#e4ebf2", linecolor="#c5d2df",
                     tickfont=dict(color="#50657b"), title_font=dict(color="#344d65"), automargin=True)
    st.plotly_chart(fig, theme=None, **kwargs)

@st.cache_data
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

st.sidebar.markdown(
    '<div class="sg-brand"><span class="sg-mark">SG</span><div>'
    '<div class="sg-brand-name">StudentGuard AI</div>'
    '<div class="sg-brand-sub">Academic analytics</div></div></div>', unsafe_allow_html=True)
page = st.sidebar.radio("Navigation", ["Overview", "Student profile", "Risk insights",
                                      "Improvement plans", "What-if simulator"])
st.sidebar.divider()
st.sidebar.caption("University demo · Synthetic data")

if page == "Overview":
    header("Dashboard overview", "A clear view of academic performance and early warning indicators.")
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
    card_row([
        ("Students", f"{len(view):,}", "students", "In current selection"),
        ("High risk", int((view.Risk == "High").sum()), "risk", "Flagged for review"),
        ("Avg attendance", f"{view.Attendance_Percentage.mean():.1f}%", "attendance", "Across selected students"),
        ("Predicted marks", f"{view.Predicted_Marks.mean():.1f}/100", "marks", "Mean model estimate"),
    ])
    section("Performance overview")
    left, right = st.columns(2)
    with left:
        render_chart(px.pie(view, names="Risk", hole=.62, color="Risk",
                            color_discrete_map=RISK_COLORS, title="Risk distribution"), width="stretch")
    with right:
        render_chart(px.scatter(view, x="Attendance_Percentage", y="Predicted_Marks",
                                color="Risk", color_discrete_map=RISK_COLORS,
                                title="Attendance and predicted marks", hover_data=["Student_ID"]), width="stretch")
    section("Students requiring attention")
    st.dataframe(view[view.Risk != "Low"].sort_values("High_Risk_Probability", ascending=False)
                 [["Student_ID","Student_Name","Department","Risk","Predicted_Marks","High_Risk_Probability"]],
                 width="stretch", hide_index=True)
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
            ("Predicted marks", f"{student.Predicted_Marks:.1f}", "marks", "Model estimate"),
            ("Risk", student.Risk, "risk" if student.Risk == "High" else "default", "Predicted category"),
        ])
        a = data["Attendance"].query("Student_ID == @sid").sort_values("Month")
        m = data["Assessments"].query("Student_ID == @sid")
        section("Academic performance")
        left, right = st.columns(2)
        with left:
            render_chart(px.line(a, x="Month", y="Attendance_Percentage", markers=True,
                                 range_y=[0,100], title="Monthly attendance"), width="stretch")
        with right:
            render_chart(px.bar(m, x="Subject", y=["Internal_Marks","Assignment_Score","Practical_Marks"],
                                range_y=[0,100], barmode="group", title="Subject assessments"), width="stretch")
        section("Assessment records")
        st.dataframe(m, width="stretch", hide_index=True)
    elif page == "Risk insights":
        header("AI risk insights", "Explore the model factors behind this synthetic student's prediction.")
        card_row([("High-risk probability", f"{student.High_Risk_Probability:.1%}", "risk", "Model estimate"),
                  ("Predicted marks", f"{student.Predicted_Marks:.1f}", "marks", "Out of 100"),
                  ("Risk category", student.Risk, "default", "Predicted category")])
        section("Prediction explanations")
        e = data["Explanations"].query("Prediction_ID == @pid").copy().sort_values("High_Risk_Impact")
        render_chart(px.bar(e, x="High_Risk_Impact", y="Feature", orientation="h",
                            color="High_Risk_Impact", color_continuous_midpoint=0,
                            color_continuous_scale=["#147d64","#e4ebf2","#b4233c"],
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
        try:
            result = simulate(model(), row, {"Attendance_Percentage": attendance, "Internal_Marks": internal})
            section("Simulated results")
            card_row([
                ("Simulated marks", f"{result['simulated_marks']:.1f}", "marks", "Out of 100"),
                ("Simulated risk", result["simulated_risk"], "default", "Scenario category"),
                ("High-risk probability", f"{result['simulated_high_risk_probability']:.1%}", "risk", "Scenario estimate"),
            ])
        except Exception as exc:
            st.error(f"Model could not run: {exc}")
        st.caption("This is a model simulation. Changing an input does not guarantee an academic outcome.")
