PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS Students (
 Student_ID TEXT PRIMARY KEY, Student_Name TEXT NOT NULL, Course TEXT NOT NULL,
 Department TEXT NOT NULL, Semester INTEGER NOT NULL CHECK(Semester BETWEEN 1 AND 12),
 Section TEXT NOT NULL, Previous_Semester_Percentage REAL CHECK(Previous_Semester_Percentage BETWEEN 0 AND 100),
 Study_Hours REAL CHECK(Study_Hours BETWEEN 0 AND 24));
CREATE TABLE IF NOT EXISTS Users (
 User_ID INTEGER PRIMARY KEY, Display_Name TEXT NOT NULL, Student_ID TEXT REFERENCES Students(Student_ID));
CREATE TABLE IF NOT EXISTS Attendance (
 Student_ID TEXT REFERENCES Students(Student_ID), Month INTEGER CHECK(Month BETWEEN 1 AND 4),
 Attendance_Percentage REAL CHECK(Attendance_Percentage BETWEEN 0 AND 100), PRIMARY KEY(Student_ID,Month));
CREATE TABLE IF NOT EXISTS Subjects (Subject TEXT PRIMARY KEY);
CREATE TABLE IF NOT EXISTS Assessments (
 Student_ID TEXT REFERENCES Students(Student_ID), Subject TEXT REFERENCES Subjects(Subject),
 Internal_Marks REAL CHECK(Internal_Marks BETWEEN 0 AND 100),
 Assignment_Score REAL CHECK(Assignment_Score BETWEEN 0 AND 100),
 Practical_Marks REAL CHECK(Practical_Marks BETWEEN 0 AND 100),
 Quiz_Average REAL CHECK(Quiz_Average BETWEEN 0 AND 100), PRIMARY KEY(Student_ID,Subject));
CREATE TABLE IF NOT EXISTS Final_Results (
 Student_ID TEXT PRIMARY KEY REFERENCES Students(Student_ID), Final_Exam_Marks REAL CHECK(Final_Exam_Marks BETWEEN 0 AND 100));
CREATE TABLE IF NOT EXISTS Predictions (
 Prediction_ID INTEGER PRIMARY KEY, Student_ID TEXT NOT NULL REFERENCES Students(Student_ID),
 Run_Date TEXT NOT NULL, Predicted_Marks REAL CHECK(Predicted_Marks BETWEEN 0 AND 100),
 Risk TEXT CHECK(Risk IN ('Low','Medium','High')), High_Risk_Probability REAL CHECK(High_Risk_Probability BETWEEN 0 AND 1),
 Regression_Model TEXT, Classification_Model TEXT);
CREATE TABLE IF NOT EXISTS Explanations (
 Prediction_ID INTEGER REFERENCES Predictions(Prediction_ID), Feature TEXT, Feature_Value REAL,
 Marks_Impact REAL, High_Risk_Impact REAL, PRIMARY KEY(Prediction_ID,Feature));
CREATE TABLE IF NOT EXISTS Interventions (
 Intervention_ID INTEGER PRIMARY KEY, Student_ID TEXT NOT NULL REFERENCES Students(Student_ID),
 Plan TEXT NOT NULL, Follow_Up_Date TEXT, Status TEXT CHECK(Status IN ('Planned','In progress','Completed')),
 Before_Marks REAL CHECK(Before_Marks BETWEEN 0 AND 100), After_Marks REAL CHECK(After_Marks BETWEEN 0 AND 100));
CREATE TABLE IF NOT EXISTS Teacher_Feedback (
 Feedback_ID INTEGER PRIMARY KEY, Student_ID TEXT REFERENCES Students(Student_ID), Feedback_Date TEXT, Feedback TEXT);
CREATE TABLE IF NOT EXISTS Recommendations (
 Recommendation_ID INTEGER PRIMARY KEY, Prediction_ID INTEGER REFERENCES Predictions(Prediction_ID),
 Reason TEXT NOT NULL, Recommendation TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS idx_predictions_student ON Predictions(Student_ID,Prediction_ID);
CREATE INDEX IF NOT EXISTS idx_interventions_student ON Interventions(Student_ID);
CREATE INDEX IF NOT EXISTS idx_recommendations_prediction ON Recommendations(Prediction_ID);
CREATE VIEW IF NOT EXISTS Latest_Predictions AS
 SELECT p.* FROM Predictions p WHERE p.Prediction_ID =
 (SELECT MAX(q.Prediction_ID) FROM Predictions q WHERE q.Student_ID=p.Student_ID);
CREATE VIEW IF NOT EXISTS Student_Summary AS
 SELECT s.*, a.Attendance_Percentage, m.Internal_Marks, m.Assignment_Score, m.Practical_Marks,
 m.Quiz_Average, f.Final_Exam_Marks, p.Prediction_ID, p.Run_Date, p.Predicted_Marks, p.Risk,
 p.High_Risk_Probability
 FROM Students s
 LEFT JOIN (SELECT Student_ID, AVG(Attendance_Percentage) Attendance_Percentage FROM Attendance GROUP BY Student_ID) a USING(Student_ID)
 LEFT JOIN (SELECT Student_ID, AVG(Internal_Marks) Internal_Marks, AVG(Assignment_Score) Assignment_Score,
 AVG(Practical_Marks) Practical_Marks, AVG(Quiz_Average) Quiz_Average FROM Assessments GROUP BY Student_ID) m USING(Student_ID)
 LEFT JOIN Final_Results f USING(Student_ID)
 LEFT JOIN Latest_Predictions p USING(Student_ID);
