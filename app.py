"""StudentGuard AI local synthetic academic analytics dashboard."""
from pathlib import Path
import sqlite3
import joblib
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parent
DB = ROOT / "database" / "studentguard.sqlite"
MODEL = ROOT / "models" / "bundle.joblib"
COLORS = {"High": "#b42318", "Medium": "#9a5b00", "Low": "#147d53"}
px.defaults.color_discrete_sequence = ["#3157c8", "#6941b5", "#147d53"]

st.set_page_config(page_title="StudentGuard AI", page_icon="🎓", layout="wide")
st.markdown("""
<style>
.stApp, [data-testid="stAppViewContainer"] { background: #f1f5f9; color: #172b4d; }
[data-testid="stAppViewContainer"] h1, [data-testid="stAppViewContainer"] h2,
[data-testid="stAppViewContainer"] h3, [data-testid="stMarkdownContainer"] p,
[data-testid="stCaptionContainer"] { color: #172b4d; }
[data-testid="stMetric"] {
    background: #ffffff; border: 1px solid #cbd5e1; border-radius: 14px;
    padding: 18px 20px; box-shadow: 0 2px 8px rgba(23,43,77,.06);
}
[data-testid="stMetricLabel"], [data-testid="stMetricLabel"] *,
[data-testid="stMetricValue"], [data-testid="stMetricValue"] * {
    color: #172b4d !important; opacity: 1 !important;
}
[data-testid="stMetricLabel"] { font-weight: 600; }
[data-testid="stMetricValue"] { font-weight: 700; }
[data-testid="stSidebar"], [data-testid="stSidebarContent"] { background: #142442; }
[data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3, [data-testid="stSidebar"] p,
[data-testid="stSidebar"] label, [data-testid="stSidebar"] span {
    color: #f1f5ff !important;
}
[data-testid="stSidebar"] [data-baseweb="select"] > div {
    background: #ffffff !important; border-color: #a8b8d0 !important;
}
[data-testid="stSidebar"] [data-baseweb="select"] *,
[data-baseweb="popover"] [role="listbox"] * { color: #172b4d !important; }
.sg-header {
    background: linear-gradient(110deg,#142442,#2747ae,#6241a5);
    padding: 24px 30px; border-radius: 16px; margin-bottom: 20px;
}
.sg-header h1 { color: #ffffff !important; margin: 0; font-size: 34px; }
.sg-header p { color: #e7edff !important; margin: 6px 0 0; }
</style>
""", unsafe_allow_html=True)

def render_chart(fig, **kwargs):
    fig.update_layout(
        template="plotly_white", paper_bgcolor="#ffffff", plot_bgcolor="#ffffff",
        font=dict(family="Arial, sans-serif", color="#172b4d", size=14),
        title_font=dict(color="#172b4d", size=20),
        legend=dict(font=dict(color="#172b4d"), bgcolor="#ffffff"),
        hoverlabel=dict(bgcolor="#ffffff", font_color="#172b4d"),
    )
    fig.update_xaxes(gridcolor="#dce4ef", linecolor="#a8b8d0",
                     tickfont=dict(color="#344968"), title_font=dict(color="#172b4d"), automargin=True)
    fig.update_yaxes(gridcolor="#dce4ef", linecolor="#a8b8d0",
                     tickfont=dict(color="#344968"), title_font=dict(color="#172b4d"), automargin=True)
    st.plotly_chart(fig, theme=None, **kwargs)

def header(title, subtitle):
    st.markdown(f'<div class="sg-header"><h1>{title}</h1><p>{subtitle}</p></div>', unsafe_allow_html=True)

@st.cache_data
def tables():
    with sqlite3.connect(DB) as con:
        return {name: pd.read_sql_query(f"SELECT * FROM {name}", con) for name in
                ["Student_Summary", "Attendance", "Assessments", "Interventions",
                 "Teacher_Feedback", "Explanations", "Recommendations"]}

@st.cache_resource
def model():
    return joblib.load(MODEL)

def kpis(frame):
    cols = st.columns(4)
    values = [("Students", f"{len(frame):,}"),
              ("High risk", str(int((frame.Risk == "High").sum()))),
              ("Avg attendance", f"{frame.Attendance_Percentage.mean():.1f}%"),
              ("Predicted marks", f"{frame.Predicted_Marks.mean():.1f}/100")]
    for col, (label, value) in zip(cols, values):
        col.metric(label, value)

if not DB.exists():
    st.error("Database not found. Run python run.py all in the project folder first.")
    st.stop()

data = tables()
summary = data["Student_Summary"].dropna(subset=["Predicted_Marks"]).copy()
if summary.empty:
    st.warning("No predictions yet. Run python run.py all first.")
    st.stop()

st.sidebar.title("🎓 StudentGuard AI")
st.sidebar.caption("Academic analytics")
page = st.sidebar.radio("Navigation", ["Overview", "Student profile", "Risk insights",
                                      "Improvement plans", "What-if simulator"])
st.sidebar.divider()
st.sidebar.caption("University demonstration · Synthetic data")

if page == "Overview":
    header("Dashboard overview", "Academic performance and early warning")
    with st.sidebar:
        st.subheader("Filters")
        dept = st.selectbox("Department", ["All"] + sorted(summary.Department.unique().tolist()))
        semester = st.selectbox("Semester", ["All"] + sorted(summary.Semester.unique().tolist()))
        section = st.selectbox("Section", ["All"] + sorted(summary.Section.unique().tolist()))
    view = summary.copy()
    for col, value in [("Department", dept), ("Semester", semester), ("Section", section)]:
        if value != "All":
            view = view[view[col] == value]
    if view.empty:
        st.info("No students match these filters.")
        st.stop()
    kpis(view)
    left, right = st.columns(2)
    with left:
        fig = px.pie(view, names="Risk", hole=.58, color="Risk",
                     color_discrete_map=COLORS, title="Risk distribution")
        render_chart(fig, width="stretch")
    with right:
        fig = px.scatter(view, x="Attendance_Percentage", y="Predicted_Marks",
                         color="Risk", color_discrete_map=COLORS,
                         title="Attendance and predicted marks",
                         hover_data=["Student_ID"])
        render_chart(fig, width="stretch")
    st.subheader("Students requiring attention")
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
        cols = st.columns(4)
        for col, (label, value) in zip(cols, [
            ("Attendance", f"{student.Attendance_Percentage:.1f}%"),
            ("Internal marks", f"{student.Internal_Marks:.1f}"),
            ("Predicted marks", f"{student.Predicted_Marks:.1f}"),
            ("Risk", student.Risk)]):
            col.metric(label, value)
        a = data["Attendance"].query("Student_ID == @sid").sort_values("Month")
        m = data["Assessments"].query("Student_ID == @sid")
        left, right = st.columns(2)
        with left:
            render_chart(px.line(a, x="Month", y="Attendance_Percentage", markers=True,
                                    range_y=[0,100], title="Monthly attendance"), width="stretch")
        with right:
            render_chart(px.bar(m, x="Subject", y=["Internal_Marks","Assignment_Score","Practical_Marks"],
                                   range_y=[0,100], title="Subject assessments"), width="stretch")
        st.dataframe(m, width="stretch", hide_index=True)
    elif page == "Risk insights":
        header("AI risk insights", "Model explanations for the selected synthetic student")
        st.metric("High-risk probability", f"{student.High_Risk_Probability:.1%}")
        e = data["Explanations"].query("Prediction_ID == @pid").copy()
        e = e.sort_values("High_Risk_Impact")
        render_chart(px.bar(e, x="High_Risk_Impact", y="Feature", orientation="h",
                               color="High_Risk_Impact", color_continuous_scale=["#147d53","#dce4ef","#b42318"],
                               title="Feature impact on high-risk probability"), width="stretch")
        render_chart(px.bar(e, x="Marks_Impact", y="Feature", orientation="h",
                               title="Feature impact on predicted marks"), width="stretch")
        st.caption("SHAP values describe model associations relative to a background sample. They do not establish causation.")
    elif page == "Improvement plans":
        header("Improvement plans", "Academic recommendations and follow-up")
        rec = data["Recommendations"].query("Prediction_ID == @pid")
        for r in rec.itertuples():
            st.subheader(r.Reason)
            st.write(r.Recommendation)
        st.subheader("Intervention history")
        st.dataframe(data["Interventions"].query("Student_ID == @sid"), width="stretch", hide_index=True)
        st.subheader("Teacher feedback")
        st.dataframe(data["Teacher_Feedback"].query("Student_ID == @sid"), width="stretch", hide_index=True)
    else:
        header("What-if simulator", "Explore hypothetical academic inputs")
        if not MODEL.exists():
            st.warning("Train a model with python run.py all first.")
            st.stop()
        from analytics.tools import simulate
        attendance = st.slider("Hypothetical attendance (%)", 0, 100,
                               int(round(student.Attendance_Percentage)))
        internal = st.slider("Hypothetical internal marks", 0, 100, int(round(student.Internal_Marks)))
        row = student.copy()
        attendance_rows = data["Attendance"].query("Student_ID == @sid").sort_values("Month")
        row["Attendance_Change"] = (float(attendance_rows.Attendance_Percentage.iloc[-1] -
                                          attendance_rows.Attendance_Percentage.iloc[0])
                                    if len(attendance_rows) else 0.0)
        try:
            result = simulate(model(), row, {"Attendance_Percentage": attendance, "Internal_Marks": internal})
            cols = st.columns(3)
            cols[0].metric("Simulated marks", f"{result['simulated_marks']:.1f}")
            cols[1].metric("Simulated risk", result["simulated_risk"])
            cols[2].metric("High-risk probability", f"{result['simulated_high_risk_probability']:.1%}")
        except Exception as exc:
            st.error(f"Model could not run: {exc}")
        st.caption("This is a model simulation. Changing an input does not guarantee an academic outcome.")

