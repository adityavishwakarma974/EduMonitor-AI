# 🎓 StudentGuard AI
### AI-Powered Student Performance Prediction & Early Warning System

<p align="center">
  An intelligent academic analytics platform that predicts student performance, identifies academic risks, and provides personalized improvement recommendations.
</p>

<p align="center">
  <a href="https://studentguard1.streamlit.app/">
    🚀 Live Demo
  </a>
  |
  <a href="https://github.com/adityavishwakarma974/STUDENTGUARD-AI">
    💻 GitHub Repository
  </a>
</p>

---

## 🌟 Overview

**StudentGuard AI** is an AI-powered student performance prediction and early warning system designed to help educational institutions monitor academic progress and identify students who may be at risk.

The platform uses Machine Learning, Explainable AI (SHAP), and interactive dashboards to analyze academic records, predict final marks, detect performance risks, and generate personalized recommendations.

It aims to support teachers and institutions in making data-driven academic decisions.

## 🚀 Live Application

Experience the project here:

-- https://studentguard1.streamlit.app/ --

## ✨ Key Features

- 📊 **Interactive Dashboard:** Monitor overall academic performance and student statistics.
- 🤖 **AI-Based Prediction:** Predict students' final academic marks using machine learning.
- ⚠️ **Early Risk Detection:** Identify students with Low, Medium, and High academic risk.
- 🔍 **Explainable AI:** Understand prediction factors using SHAP explanations.
- 👨‍🎓 **Student Profiles:** View individual attendance, internal marks, and academic progress.
- 💡 **Personalized Recommendations:** Generate suggestions to improve student performance.
- 📈 **Academic Analytics:** Analyze attendance, assessments, and performance trends.
- 🎯 **What-If Simulator:** Explore hypothetical attendance scenarios and their predicted impact.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Interactive web application |
| Pandas | Data processing and analysis |
| NumPy | Numerical computations |
| Scikit-learn | Machine Learning |
| SHAP | Explainable AI |
| Plotly | Interactive visualizations |
| SQLite | Database management |
| Joblib | Model persistence |

## 📂 Project Structure

```text
STUDENTGUARD-AI/
│
├── app.py
├── pipeline.py
├── run.py
├── requirements.txt
├── requirements-web.txt
│
├── data/
├── preprocessing/
├── database/
├── machine_learning/
├── models/
├── explainability/
├── recommendation/
├── analytics/
├── powerbi/
├── reports/
├── documentation/
│
├── tests/
├── README.md
└── LICENSE
```

## ⚙️ Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/adityavishwakarma974/STUDENTGUARD-AI.git
```

### 2. Navigate to Project Directory

```bash
cd STUDENTGUARD-AI
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Generate Data and Train the Model

```bash
python run.py all
```

### 6. Run the Streamlit Application

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal to access the dashboard.

## 📊 Dashboard Modules

1. **Overview:** Displays academic performance KPIs, risk distribution, and students requiring attention.
2. **Student Profile:** Shows individual academic performance, attendance, and assessment history.
3. **Risk Insights:** Explains AI predictions and important factors affecting student risk.
4. **Improvement Plans:** Displays personalized recommendations and intervention history.
5. **What-If Simulator:** Simulates hypothetical academic scenarios.

## 🧠 Machine Learning & Explainable AI

StudentGuard AI uses machine learning models to estimate final academic marks and identify potential academic risks.

SHAP (SHapley Additive exPlanations) helps explain how different academic factors influence model predictions.

The system uses factors such as:

- Attendance percentage
- Internal assessment marks
- Assignment performance
- Practical marks
- Historical academic performance

## 🎯 Project Objectives

- Identify academically at-risk students at an early stage.
- Improve academic monitoring and decision-making.
- Support data-driven educational planning.
- Provide explainable AI-based academic insights.
- Recommend targeted academic improvement activities.

## ⚠️ Important Limitations

- This project is an academic demonstration using synthetic student data.
- Predictions are estimates and should not be treated as guaranteed outcomes.
- Model explanations show associations, not causation.
- Predictions require human review, especially for high-risk classifications.
- Authentication and role-based access controls have not been implemented or verified.
- The application should not be used with real student records without appropriate security, privacy, and institutional review.

## 🔮 Future Enhancements

- Student and teacher authentication.
- Real-time academic data integration.
- Advanced machine learning models.
- Automated notifications for at-risk students.
- Improved Power BI integration.
- Secure institutional deployment.

## 👨‍💻 Author

**Aditya Vishwakarma**

GitHub: https://github.com/adityavishwakarma974

## 📜 License

This project is licensed under the MIT License.

---

<p align="center">
  ⭐ If you find this project useful, consider giving it a star on GitHub!
</p>

**StudentGuard AI – Predict Early. Support Better. Improve Together.**
