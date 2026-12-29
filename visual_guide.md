# Power BI visual construction guide

Use 16:9 pages. Set the page canvas to 1280 × 720. Navy #142442 sidebar, light #F1F4F9 canvas, white visuals, blue #365AD9 and purple #8A70DC accents. Risk colors are High #DC4545, Medium #D88920, Low #269664.

Place KPI cards across the top, then arrange the visuals in a two-column grid. Add a scrollable detail area or a linked detail page when more space is needed. Use the mockups folder as layout references. All scores use a 0–100 scale. For table and matrix entries, the category column lists rows and the value column lists values. For cards use the named measure or field. Use the summary table for unqualified fields.

Teacher KPI cards by page

1. [Total Students], [High Risk Students], [Medium Risk Students], [Low Risk Students]
2. [Total Students], [Average Attendance], [Average Internal Marks], AVERAGE(Student_Summary[Practical_Marks])
3. [Average Predicted Marks], [High Risk Students], [Average High Risk Probability], [Declining Students]
4. [Students Requiring Intervention], COUNTROWS(Interventions), completed count using Status filter, next follow-up using MIN(Interventions[Follow_Up_Date])
5. DISTINCTCOUNT(Student_Summary[Course]), DISTINCTCOUNT(Student_Summary[Department]), [Average Predicted Marks], [Academic Improvement Percentage]

Student KPI cards by page

1. [Average Attendance], [Average Internal Marks], [Average Predicted Marks], selected Risk text card
2. [Mean Subject Score], AVERAGE(Student_Summary[Assignment_Score]), [Average Internal Marks], AVERAGE(Student_Summary[Previous_Semester_Percentage])
3. [Average Predicted Marks], selected Risk text card, [Average High Risk Probability], [Declining Students]
4. count weak subjects using Internal_Marks < 60, [Average Attendance], AVERAGE(Student_Summary[Study_Hours]), AVERAGE(Student_Summary[Assignment_Score])
5. COUNTROWS(Interventions), completed count using Status filter, [Academic Improvement Percentage], next follow-up using MIN(Interventions[Follow_Up_Date])

## Teacher 1 — Dashboard overview

| Type and title | X / rows | Y / values | Legend | Visual filter |
|---|---|---|---|---|
| Donut · Risk distribution | Student_Summary[Risk] | [Total Students] | Risk | None |
| Line · Academic performance trend | Academic_Trend[Period] | AVERAGE(Academic_Trend[Score]) | — | Sort Period by Period_Order |
| Column · Attendance analysis | Attendance[Month] | AVERAGE(Attendance[Attendance_Percentage]) | Student_Summary[Department] | None |
| Table · Immediate attention | Student_ID, Student_Name, Risk | Predicted_Marks, High_Risk_Probability | — | Risk = High |
| Bar · Top academic risk factors | Explanations[Feature] | [Mean Absolute Risk Impact] | — | Latest predictions |

Use white backgrounds, 8 px corner radius and navy titles. Use blue for numeric series, purple for comparison, and the risk palette for risk categories. Show score axes from 0 to 100 and probability axes from 0 to 1. Add Student_ID and Risk as tooltips where relevant.

## Teacher 2 — Student management

| Type and title | X / rows | Y / values | Legend | Visual filter |
|---|---|---|---|---|
| Table · Student directory | Student_ID, Student_Name, Course, Semester | Attendance_Percentage, Internal_Marks, Assignment_Score, Practical_Marks | — | Search student slicer |
| Bar · Subject performance | Assessments[Subject] | [Mean Subject Score] | — | Selected student |
| Table · Academic profile | Student_Name, Previous_Semester_Percentage | Predicted_Marks, Risk | — | Drill through Student_ID |
| Column · Previous semester | Student_Name | Previous_Semester_Percentage | — | Selected student |

Use white backgrounds, 8 px corner radius and navy titles. Use blue for numeric series, purple for comparison, and the risk palette for risk categories. Show score axes from 0 to 100 and probability axes from 0 to 1. Add Student_ID and Risk as tooltips where relevant.

## Teacher 3 — AI performance and risk

| Type and title | X / rows | Y / values | Legend | Visual filter |
|---|---|---|---|---|
| Donut · Risk distribution | Risk | [Total Students] | Risk | None |
| Bar · SHAP feature importance | Explanations[Feature] | [Mean Absolute Risk Impact] | — | Latest predictions |
| Bar · Individual risk explanation | Explanations[Feature] | [Mean Risk Impact] | — | Selected student |
| Table · Prediction analysis | Student_ID, Risk | Predicted_Marks, High_Risk_Probability | — | None |
| Card · Declining students | — | [Declining Students] | — | None |

Use white backgrounds, 8 px corner radius and navy titles. Use blue for numeric series, purple for comparison, and the risk palette for risk categories. Show score axes from 0 to 100 and probability axes from 0 to 1. Add Student_ID and Risk as tooltips where relevant.

## Teacher 4 — Interventions and recommendations

| Type and title | X / rows | Y / values | Legend | Visual filter |
|---|---|---|---|---|
| Table · Recommended interventions | Student_Name, Recommendations[Recommendation] | Recommendations[Reason] | — | Risk = High or Medium |
| Table · Mentoring records | Interventions[Student_ID], Plan, Status | Before_Marks, After_Marks | — | None |
| Table · Follow-up schedule | Student_ID, Follow_Up_Date, Status | — | — | Sort Follow_Up_Date ascending |
| Column · Before and after | Interventions[Student_ID] | AVERAGE(Before_Marks), AVERAGE(After_Marks) | — | Status = Completed |

Use white backgrounds, 8 px corner radius and navy titles. Use blue for numeric series, purple for comparison, and the risk palette for risk categories. Show score axes from 0 to 100 and probability axes from 0 to 1. Add Student_ID and Risk as tooltips where relevant.

## Teacher 5 — Reports and analytics

| Type and title | X / rows | Y / values | Legend | Visual filter |
|---|---|---|---|---|
| Bar · Course comparison | Course | [Average Predicted Marks] | — | None |
| Column · Semester results | Semester | [Average Actual Marks] | — | None |
| Matrix · Subject performance | Department, Assessments[Subject] | [Mean Subject Score] | — | None |
| Column · Intervention effectiveness | Interventions[Status] | [Academic Improvement Percentage] | — | Completed records |
| Column · Department comparison | Department | [Average Predicted Marks] | — | None |
| Line · Attendance trends | Attendance[Month] | AVERAGE(Attendance[Attendance_Percentage]) | Department | None |
| Donut · Risk report | Risk | [Total Students] | Risk | None |
| Bar · Academic improvement | Course | [Academic Improvement Percentage] | — | None |

Use white backgrounds, 8 px corner radius and navy titles. Use blue for numeric series, purple for comparison, and the risk palette for risk categories. Show score axes from 0 to 100 and probability axes from 0 to 1. Add Student_ID and Risk as tooltips where relevant.

## Student 1 — My dashboard

| Type and title | X / rows | Y / values | Legend | Visual filter |
|---|---|---|---|---|
| Table · Academic overview | Course, Semester | Attendance_Percentage, Internal_Marks | — | Single synthetic student |
| Card · Predicted marks | — | [Average Predicted Marks] | — | None |
| Table · Recent results | Assessments[Subject] | Internal_Marks, Assignment_Score | — | None |
| Table · Next steps | Recommendations[Reason] | Recommendation | — | None |

Use white backgrounds, 8 px corner radius and navy titles. Use blue for numeric series, purple for comparison, and the risk palette for risk categories. Show score axes from 0 to 100 and probability axes from 0 to 1. Add Student_ID and Risk as tooltips where relevant.

## Student 2 — My performance

| Type and title | X / rows | Y / values | Legend | Visual filter |
|---|---|---|---|---|
| Bar · Subject-wise marks | Assessments[Subject] | Internal_Marks | — | None |
| Column · Assignment scores | Assessments[Subject] | Assignment_Score | — | None |
| Column · Internal assessments | Assessments[Subject] | Internal_Marks | — | None |
| Line · Progress chart | Academic_Trend[Period] | AVERAGE(Academic_Trend[Score]) | — | Sort Period by Period_Order |

Use white backgrounds, 8 px corner radius and navy titles. Use blue for numeric series, purple for comparison, and the risk palette for risk categories. Show score axes from 0 to 100 and probability axes from 0 to 1. Add Student_ID and Risk as tooltips where relevant.

## Student 3 — AI performance insights

| Type and title | X / rows | Y / values | Legend | Visual filter |
|---|---|---|---|---|
| Bar · Prediction explanation | Explanations[Feature] | [Mean Marks Impact] | — | None |
| Bar · Factors increasing risk | Explanations[Feature] | [Mean Risk Impact] | — | Impact > 0 |
| Bar · Factors reducing risk | Explanations[Feature] | [Mean Risk Impact] | — | Impact < 0 |
| Table · Improvement areas | Recommendations[Reason] | Recommendation | — | None |

Use white backgrounds, 8 px corner radius and navy titles. Use blue for numeric series, purple for comparison, and the risk palette for risk categories. Show score axes from 0 to 100 and probability axes from 0 to 1. Add Student_ID and Risk as tooltips where relevant.

## Student 4 — My improvement plan

| Type and title | X / rows | Y / values | Legend | Visual filter |
|---|---|---|---|---|
| Table · Personal recommendations | Recommendations[Reason] | Recommendation | — | None |
| Bar · Subject priorities | Assessments[Subject] | Internal_Marks | — | Internal_Marks < 60 |
| Table · Study activities | Recommendations[Reason] | Recommendation | — | Reason = Subject weakness |
| Card · Attendance target | — | 75 | — | Static target in text box |

Use white backgrounds, 8 px corner radius and navy titles. Use blue for numeric series, purple for comparison, and the risk palette for risk categories. Show score axes from 0 to 100 and probability axes from 0 to 1. Add Student_ID and Risk as tooltips where relevant.

## Student 5 — My progress and feedback

| Type and title | X / rows | Y / values | Legend | Visual filter |
|---|---|---|---|---|
| Table · Teacher feedback | Teacher_Feedback[Feedback_Date] | Feedback | — | None |
| Table · Assigned tasks | Interventions[Plan], Status | Follow_Up_Date | — | None |
| Table · Intervention history | Interventions[Student_ID] | Before_Marks, After_Marks | — | None |
| Line · Academic trends | Academic_Trend[Period] | AVERAGE(Academic_Trend[Score]) | — | Sort Period by Period_Order |

Use white backgrounds, 8 px corner radius and navy titles. Use blue for numeric series, purple for comparison, and the risk palette for risk categories. Show score axes from 0 to 100 and probability axes from 0 to 1. Add Student_ID and Risk as tooltips where relevant.

Teacher pages use Semester, Course, Department and Section slicers from Student_Summary. Add a Student_ID slicer with search on the management page. Configure a drill-through page using Student_ID as the drill-through field and keep all filters. Use a back button.

Student layouts are demonstrated with the separate single-student synthetic extract. This extract is not a deployed access-control system. Do not distribute the teacher dataset as a student report.