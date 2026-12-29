"""Build visual specifications and a one-student synthetic demonstration extract."""
from pathlib import Path
import pandas as pd
from analytics.create_mockups import PAGES
from preprocessing.prepare import ROOT

# Type, title, category or X, value or Y, legend, filter
V = {
"Teacher": [
 [("Donut","Risk distribution","Student_Summary[Risk]","[Total Students]","Risk",""),
  ("Line","Academic performance trend","Academic_Trend[Period]","AVERAGE(Academic_Trend[Score])","","Sort Period by Period_Order"),
  ("Column","Attendance analysis","Attendance[Month]","AVERAGE(Attendance[Attendance_Percentage])","Student_Summary[Department]",""),
  ("Table","Immediate attention","Student_ID, Student_Name, Risk","Predicted_Marks, High_Risk_Probability","","Risk = High"),
  ("Bar","Top academic risk factors","Explanations[Feature]","[Mean Absolute Risk Impact]","","Latest predictions")],
 [("Table","Student directory","Student_ID, Student_Name, Course, Semester","Attendance_Percentage, Internal_Marks, Assignment_Score, Practical_Marks","","Search student slicer"),
  ("Bar","Subject performance","Assessments[Subject]","[Mean Subject Score]","","Selected student"),
  ("Table","Academic profile","Student_Name, Previous_Semester_Percentage","Predicted_Marks, Risk","","Drill through Student_ID"),
  ("Column","Previous semester","Student_Name","Previous_Semester_Percentage","","Selected student")],
 [("Donut","Risk distribution","Risk","[Total Students]","Risk",""),
  ("Bar","SHAP feature importance","Explanations[Feature]","[Mean Absolute Risk Impact]","","Latest predictions"),
  ("Bar","Individual risk explanation","Explanations[Feature]","[Mean Risk Impact]","","Selected student"),
  ("Table","Prediction analysis","Student_ID, Risk","Predicted_Marks, High_Risk_Probability","",""),
  ("Card","Declining students","","[Declining Students]","","")],
 [("Table","Recommended interventions","Student_Name, Recommendations[Recommendation]","Recommendations[Reason]","","Risk = High or Medium"),
  ("Table","Mentoring records","Interventions[Student_ID], Plan, Status","Before_Marks, After_Marks","",""),
  ("Table","Follow-up schedule","Student_ID, Follow_Up_Date, Status","","","Sort Follow_Up_Date ascending"),
  ("Column","Before and after","Interventions[Student_ID]","AVERAGE(Before_Marks), AVERAGE(After_Marks)","","Status = Completed")],
 [("Bar","Course comparison","Course","[Average Predicted Marks]","",""),
  ("Column","Semester results","Semester","[Average Actual Marks]","",""),
  ("Matrix","Subject performance","Department, Assessments[Subject]","[Mean Subject Score]","",""),
  ("Column","Intervention effectiveness","Interventions[Status]","[Academic Improvement Percentage]","","Completed records"),
  ("Column","Department comparison","Department","[Average Predicted Marks]","",""),
  ("Line","Attendance trends","Attendance[Month]","AVERAGE(Attendance[Attendance_Percentage])","Department",""),
  ("Donut","Risk report","Risk","[Total Students]","Risk",""),
  ("Bar","Academic improvement","Course","[Academic Improvement Percentage]","","")]
],
"Student": [
 [("Table","Academic overview","Course, Semester","Attendance_Percentage, Internal_Marks","","Single synthetic student"),
  ("Card","Predicted marks","","[Average Predicted Marks]","",""),
  ("Table","Recent results","Assessments[Subject]","Internal_Marks, Assignment_Score","",""),
  ("Table","Next steps","Recommendations[Reason]","Recommendation","","")],
 [("Bar","Subject-wise marks","Assessments[Subject]","Internal_Marks","",""),
  ("Column","Assignment scores","Assessments[Subject]","Assignment_Score","",""),
  ("Column","Internal assessments","Assessments[Subject]","Internal_Marks","",""),
  ("Line","Progress chart","Academic_Trend[Period]","AVERAGE(Academic_Trend[Score])","","Sort Period by Period_Order")],
 [("Bar","Prediction explanation","Explanations[Feature]","[Mean Marks Impact]","",""),
  ("Bar","Factors increasing risk","Explanations[Feature]","[Mean Risk Impact]","","Impact > 0"),
  ("Bar","Factors reducing risk","Explanations[Feature]","[Mean Risk Impact]","","Impact < 0"),
  ("Table","Improvement areas","Recommendations[Reason]","Recommendation","","")],
 [("Table","Personal recommendations","Recommendations[Reason]","Recommendation","",""),
  ("Bar","Subject priorities","Assessments[Subject]","Internal_Marks","","Internal_Marks < 60"),
  ("Table","Study activities","Recommendations[Reason]","Recommendation","","Reason = Subject weakness"),
  ("Card","Attendance target","","75","", "Static target in text box")],
 [("Table","Teacher feedback","Teacher_Feedback[Feedback_Date]","Feedback","",""),
  ("Table","Assigned tasks","Interventions[Plan], Status","Follow_Up_Date","",""),
  ("Table","Intervention history","Interventions[Student_ID]","Before_Marks, After_Marks","",""),
  ("Line","Academic trends","Academic_Trend[Period]","AVERAGE(Academic_Trend[Score])","","Sort Period by Period_Order")]
]}

def build():
    out = ROOT/"powerbi"
    lines = ["# Power BI visual construction guide", "",
      "Use 16:9 pages. Set the page canvas to 1280 × 720. Navy #142442 sidebar, light #F1F4F9 canvas, white visuals, blue #365AD9 and purple #8A70DC accents. Risk colors are High #DC4545, Medium #D88920, Low #269664.",
      "", "Place KPI cards across the top, then arrange the visuals in a two-column grid. Add a scrollable detail area or a linked detail page when more space is needed. Use the mockups folder as layout references. All scores use a 0–100 scale. For table and matrix entries, the category column lists rows and the value column lists values. For cards use the named measure or field. Use the summary table for unqualified fields.",
      "", "Teacher KPI cards by page", "",
      "1. [Total Students], [High Risk Students], [Medium Risk Students], [Low Risk Students]",
      "2. [Total Students], [Average Attendance], [Average Internal Marks], AVERAGE(Student_Summary[Practical_Marks])",
      "3. [Average Predicted Marks], [High Risk Students], [Average High Risk Probability], [Declining Students]",
      "4. [Students Requiring Intervention], COUNTROWS(Interventions), completed count using Status filter, next follow-up using MIN(Interventions[Follow_Up_Date])",
      "5. DISTINCTCOUNT(Student_Summary[Course]), DISTINCTCOUNT(Student_Summary[Department]), [Average Predicted Marks], [Academic Improvement Percentage]",
      "", "Student KPI cards by page", "",
      "1. [Average Attendance], [Average Internal Marks], [Average Predicted Marks], selected Risk text card",
      "2. [Mean Subject Score], AVERAGE(Student_Summary[Assignment_Score]), [Average Internal Marks], AVERAGE(Student_Summary[Previous_Semester_Percentage])",
      "3. [Average Predicted Marks], selected Risk text card, [Average High Risk Probability], [Declining Students]",
      "4. count weak subjects using Internal_Marks < 60, [Average Attendance], AVERAGE(Student_Summary[Study_Hours]), AVERAGE(Student_Summary[Assignment_Score])",
      "5. COUNTROWS(Interventions), completed count using Status filter, [Academic Improvement Percentage], next follow-up using MIN(Interventions[Follow_Up_Date])"]
    for role, pages in PAGES.items():
        for i,(title,_,_) in enumerate(pages):
            lines += ["", f"## {role} {i+1} — {title}", "",
                      "| Type and title | X / rows | Y / values | Legend | Visual filter |",
                      "|---|---|---|---|---|"]
            for typ,name,x,y,legend,filt in V[role][i]:
                lines.append(f"| {typ} · {name} | {x or '—'} | {y or '—'} | {legend or '—'} | {filt or 'None'} |")
            lines += ["", "Use white backgrounds, 8 px corner radius and navy titles. Use blue for numeric series, purple for comparison, and the risk palette for risk categories. Show score axes from 0 to 100 and probability axes from 0 to 1. Add Student_ID and Risk as tooltips where relevant."]
    lines += ["", "Teacher pages use Semester, Course, Department and Section slicers from Student_Summary. Add a Student_ID slicer with search on the management page. Configure a drill-through page using Student_ID as the drill-through field and keep all filters. Use a back button.",
              "", "Student layouts are demonstrated with the separate single-student synthetic extract. This extract is not a deployed access-control system. Do not distribute the teacher dataset as a student report."]
    (out/"visual_guide.md").write_text("\n".join(lines), encoding="utf-8")
    source = out/"data"
    target = out/"student_demo"
    target.mkdir(exist_ok=True)
    intervention = pd.read_csv(source/"Interventions.csv")
    sid = intervention.Student_ID.iloc[0] if len(intervention) else "SG0001"
    summary = pd.read_csv(source/"Student_Summary.csv")
    pid = summary.loc[summary.Student_ID == sid, "Prediction_ID"].iloc[0]
    for name in ["Student_Summary","Attendance","Assessments","Interventions","Teacher_Feedback","Academic_Trend"]:
        df = pd.read_csv(source/f"{name}.csv")
        df[df.Student_ID == sid].to_csv(target/f"{name}.csv", index=False)
    for name in ["Explanations","Recommendations","Latest_Predictions","Predictions"]:
        df = pd.read_csv(source/f"{name}.csv")
        df[df.Prediction_ID == pid].to_csv(target/f"{name}.csv", index=False)

if __name__ == "__main__":
    build()
