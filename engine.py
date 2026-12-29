"""Transparent academic recommendations based on observed indicators."""
def recommend(row, subjects):
    plans = []
    if row["Attendance_Percentage"] < 75:
        plans.append(("Attendance", "Agree a weekly attendance goal with your tutor and review it in two weeks."))
    if row["Internal_Marks"] < 60:
        plans.append(("Internal marks", "Review missed topics and complete two practice questions per week."))
    if row["Assignment_Score"] < 60:
        plans.append(("Assignments", "Create a submission checklist and review one assignment with a tutor."))
    for _, subject in subjects[subjects.Subject_Score < 60].iterrows():
        plans.append(("Subject weakness", f"Review {subject.Subject} notes and complete a practice exercise with feedback."))
    if row["Internal_Marks"] < row["Previous_Semester_Percentage"] - 8:
        plans.append(("Performance decline", "Arrange a mentoring meeting and a follow-up assessment in two weeks."))
    return plans or [("Maintain progress", "Continue your study routine and review progress at the next assessment.")]
