"""Create an interactive aggregate report from the exported synthetic data."""
import pandas as pd
import plotly.express as px
from preprocessing.prepare import ROOT

def main():
    data = ROOT/"powerbi"/"data"
    s = pd.read_csv(data/"Student_Summary.csv")
    a = pd.read_csv(data/"Attendance.csv").merge(s[["Student_ID","Department"]], on="Student_ID")
    colors = {"High":"#dc4545","Medium":"#d88920","Low":"#269664"}
    charts = [
        px.histogram(s, x="Risk", color="Risk", color_discrete_map=colors, title="Risk distribution"),
        px.box(s, x="Department", y="Predicted_Marks", title="Predicted marks by department"),
        px.line(a.groupby(["Month","Department"],as_index=False).Attendance_Percentage.mean(),
                x="Month", y="Attendance_Percentage", color="Department", markers=True, title="Attendance by month")
    ]
    html = "<h1>StudentGuard AI</h1><p>Synthetic aggregate analytics</p>" + "".join(
        fig.to_html(full_html=False, include_plotlyjs=True if i == 0 else False) for i,fig in enumerate(charts))
    (ROOT/"reports"/"analytics.html").write_text(html, encoding="utf-8")

if __name__ == "__main__":
    main()
