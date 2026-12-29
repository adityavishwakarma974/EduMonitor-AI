-- One row per student with latest prediction
SELECT * FROM Student_Summary;
-- Monthly attendance and subject assessments
SELECT * FROM Attendance;
SELECT * FROM Assessments;
-- Latest prediction explanations and recommendations
SELECT e.* FROM Explanations e JOIN Latest_Predictions p ON p.Prediction_ID=e.Prediction_ID;
SELECT r.* FROM Recommendations r JOIN Latest_Predictions p ON p.Prediction_ID=r.Prediction_ID;
-- Intervention progress
SELECT Student_ID, Plan, Status, Follow_Up_Date, Before_Marks, After_Marks,
       After_Marks-Before_Marks AS Change_Points FROM Interventions;
