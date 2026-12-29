"""Create ten schematic 16:9 report layout previews using SVG."""
from pathlib import Path
from html import escape

ROOT = Path(__file__).resolve().parents[1]
PAGES = {
    "Teacher": [
        ("Dashboard overview", ["Total students", "High risk", "Medium risk", "Low risk"],
         ["Risk distribution", "Academic performance trend", "Attendance analysis", "Immediate attention"]),
        ("Student management", ["Students", "Attendance", "Internal marks", "Practical marks"],
         ["Student directory", "Subject performance", "Academic profile", "Previous semester"]),
        ("AI performance and risk", ["Predicted marks", "Risk category", "High risk probability", "Decline"],
         ["Risk distribution", "SHAP feature importance", "Individual explanation", "Prediction analysis"]),
        ("Interventions and recommendations", ["Support needed", "Open plans", "Completed", "Follow-ups"],
         ["Recommended interventions", "Mentoring records", "Follow-up schedule", "Before and after"]),
        ("Reports and analytics", ["Courses", "Departments", "Average marks", "Improvement"],
         ["Course comparison", "Semester results", "Subject performance", "Intervention effectiveness"]),
    ],
    "Student": [
        ("My dashboard", ["Attendance", "Internal marks", "Predicted marks", "Risk status"],
         ["Academic overview", "Performance summary", "Recent results", "Next steps"]),
        ("My performance", ["Subject average", "Assignments", "Internals", "Previous semester"],
         ["Subject-wise marks", "Assignment scores", "Internal assessments", "Progress chart"]),
        ("AI performance insights", ["Predicted marks", "Risk category", "High risk probability", "Key factor"],
         ["Prediction explanation", "Factors increasing risk", "Factors reducing risk", "Improvement areas"]),
        ("My improvement plan", ["Weak subjects", "Study goals", "Attendance target", "Assignment goals"],
         ["Personal recommendations", "Subject priorities", "Study activities", "Completion goals"]),
        ("My progress and feedback", ["Tasks assigned", "Tasks completed", "Recent change", "Follow-ups"],
         ["Teacher feedback", "Assigned tasks", "Intervention history", "Academic trends"]),
    ],
}

def make_mockups():
    out = ROOT / "powerbi" / "mockups"
    out.mkdir(parents=True, exist_ok=True)
    for role, pages in PAGES.items():
        for number, (title, cards, panels) in enumerate(pages, 1):
            parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720">',
                     '<rect width="1280" height="720" fill="#f1f4f9"/>',
                     '<rect width="225" height="720" fill="#142442"/>']
            def label(x, y, value, size=17, color="#203252", weight="normal"):
                parts.append(f'<text x="{x}" y="{y}" font-family="Arial" font-size="{size}" font-weight="{weight}" fill="{color}">{escape(value)}</text>')
            label(20, 48, "StudentGuard AI", 23, "#ffffff", "bold")
            label(20, 82, role + " perspective", 15, "#a8c2ff")
            for i, (name, _, _) in enumerate(pages, 1):
                y = 125 + (i-1)*72
                if i == number:
                    parts.append(f'<rect x="10" y="{y-25}" width="205" height="49" rx="8" fill="#365ad9"/>')
                words = name.split()
                lines = [" ".join(words[:3]), " ".join(words[3:])] if len(name)>24 else [name]
                for j, line in enumerate(lines):
                    label(20, y+j*18, line, 14, "#ffffff")
            label(250, 47, title, 30, weight="bold")
            label(250, 78, "Layout preview  |  Synthetic academic data", 15, "#5e6e86")
            parts.append('<rect x="250" y="94" width="1005" height="42" rx="8" fill="#dfe7f7"/>')
            label(265, 121, "Filters     Semester       Course       Department       Section", 15)
            for i, card in enumerate(cards):
                x = 250+i*254
                parts.append(f'<rect x="{x}" y="150" width="242" height="87" rx="10" fill="white"/>')
                label(x+14, 176, card, 15, "#52627a")
                label(x+14, 216, "—", 27, ["#365ad9","#dc4545","#d88920","#269664"][i], "bold")
            for i, panel in enumerate(panels):
                x, y = 250+(i%2)*508, 250+(i//2)*225
                parts.append(f'<rect x="{x}" y="{y}" width="496" height="211" rx="10" fill="white"/>')
                label(x+16, y+28, panel, 18, weight="bold")
                for j, h in enumerate([40, 72, 54, 90, 65, 100]):
                    parts.append(f'<rect x="{x+30+j*72}" y="{y+185-h}" width="40" height="{h}" rx="3" fill="{["#5276df","#8a70dc"][j%2]}"/>')
            parts.append("</svg>")
            (out / f"{role}_{number}.svg").write_text("".join(parts), encoding="utf-8")

if __name__ == "__main__":
    make_mockups()
