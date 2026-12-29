# StudentGuard AI

## 1. Project synopsis
StudentGuard AI is a university demonstration of academic early warning. It combines synthetic records, supervised learning, explainable predictions, academic recommendations and Power BI report specifications.

## 2. Abstract
The system estimates final examination marks and classifies academic risk from information available before the examination. A reproducible dataset of 600 synthetic students supports comparisons of regression and classification models. SQLite stores records and prediction history. SHAP attributes model outputs to input features, and a rule-based engine proposes study actions. The demonstration reports model performance on a held-out sample. Its results do not establish performance on real students.

## 3. Introduction
Teachers may need to identify students who would benefit from additional academic support before final examinations. StudentGuard AI demonstrates how academic indicators can inform a review process. Teachers should consider a student's circumstances and use predictions as one input to a conversation.

## 4. Problem statement
Academic records can be distributed across attendance and assessment files. Reviewing them manually makes it difficult to compare trends consistently. The project explores a reproducible method for estimating outcomes and organizing follow-up work.

## 5. Objectives
- Predict final examination marks from earlier academic information.
- Estimate Low, Medium and High academic risk.
- Explain predictions and suggest practical study actions.
- Track interventions and provide teacher and student report layouts.
- Evaluate the pipeline with held-out data and automated checks.

## 6. Literature review
Educational data mining research uses assessment and learning activity records to estimate future outcomes. The systematic review at PubMed 34297676 identifies assessment and learning management system interaction data as recurring predictors. The review in Applied Sciences 11, 237 discusses limits to generalizing models across disciplines. Lundberg and Lee introduced SHAP as a framework for attributing individual model predictions to input features. These works motivate the design while leaving the question of local validity open.

## 7. Existing system
In a spreadsheet-based workflow, staff can inspect attendance and marks directly. Such a workflow depends on manual aggregation and provides no built-in estimate of future marks. This is a conceptual baseline for the project, not a claim about a particular university.

## 8. Proposed system
The Python pipeline generates data, validates historical features, trains models and saves predictions to SQLite. Report exports support two Power BI layouts. Recommendations use explicit academic rules and interventions record follow-up status.

## 9. Software requirements specification
Functional requirements include synthetic data generation, validation, model comparison, prediction history, explanations, recommendations and CSV exports. The system supports a hypothetical attendance simulation. The demonstration runs locally with Python, SQLite and the packages in requirements.txt. Power BI Desktop is needed to assemble the reports.

The project uses synthetic data only. Authenticated report access is outside the implemented demonstration and must be independently implemented and verified before real deployment.

## 10. System architecture
```mermaid
flowchart LR
  A[Synthetic CSV records] --> B[Validation and aggregation]
  B --> C[Model training and prediction]
  C --> D[SHAP explanations]
  B --> E[Academic recommendation rules]
  D --> F[SQLite]
  E --> F
  C --> F
  F --> G[CSV report exports]
  G --> H[Power BI report layouts]
```

## 11. Data flow diagrams
Level 0 describes the academic monitoring process.

```mermaid
flowchart LR
  A[Academic records] --> B[StudentGuard AI]
  B --> C[Teacher report]
  B --> D[Student report demonstration]
```

Level 1 separates the processing stages.

```mermaid
flowchart TD
  A[Historical records] --> B[Validate and aggregate]
  B --> C[Predict marks and risk]
  C --> D[Explain predictions]
  B --> E[Generate recommendations]
  C --> F[(Academic database)]
  D --> F
  E --> F
  F --> G[Export report tables]
```

## 12. Entity relationship diagram
```mermaid
erDiagram
  Students ||--o{ Attendance : has
  Students ||--o{ Assessments : receives
  Subjects ||--o{ Assessments : describes
  Students ||--o{ Predictions : receives
  Predictions ||--o{ Explanations : contains
  Predictions ||--o{ Recommendations : contains
  Students ||--o{ Interventions : receives
  Students ||--o{ Teacher_Feedback : receives
  Students ||--o| Final_Results : has
```

## 13. UML use case diagram
```mermaid
flowchart LR
  T[Teacher] --- A((Review class trends))
  T --- B((Review intervention records))
  T --- C((Inspect student profile))
  S[Student] --- D((Review personal progress))
  S --- E((Review study recommendations))
```
The diagram describes intended report interactions. The supplied student demonstration uses a single synthetic record.

## 14. Database schema
The executable schema is in database/schema.sql. Students has one row per student. Attendance has one row per student and month, while Assessments has one row per student and subject. Subjects holds subject names. Final_Results contains historical targets. Predictions stores timestamped outputs, and Explanations and Recommendations refer to a prediction. Interventions and Teacher_Feedback record academic follow-up. Users is a directory table reserved for academic contact records. The summary view returns the latest prediction for each student. Primary and foreign keys connect records, and checks constrain score ranges.

## 15. Machine learning methodology
The prediction date is the end of month four. Features are attendance average and change, internal marks, assignment score, practical marks, previous semester percentage, quiz average and study hours. Final exam marks are the regression target and never an input. Risk labels derive from final marks using High below 50, Medium from 50 to below 70, and Low at 70 or above.

The split uses 80% for training and 20% for testing, stratified by risk. Three-fold cross-validation on the training partition selects the regression model by MAE and the classifier by macro F1. Imputation and scaling are fitted within each pipeline. Fixed model settings provide a reproducible baseline. The held-out set is used for evaluation after model fitting.

## 16. Implementation details
The generator uses a seeded random process to create correlated academic indicators and a noisy final outcome. Training compares linear regression, random forest and gradient boosting for marks. Classification compares logistic regression, decision tree, random forest and gradient boosting. The prediction stage stores results for all students. These include training examples, so the dashboard is not an independent evaluation.

SHAP permutation explanations estimate feature contributions relative to a small training background. Risk explanations use the probability of the High class. Positive values increase the model output relative to that background. Contributions are predictive associations and cannot establish causal effects. Recommendations use observed thresholds and subject scores.

## 17. Results and discussion
See results.md and reports/model_metrics.json for the actual held-out results. The classification baseline misses many high-risk cases. This matters for an early warning system even when overall accuracy appears reasonable. Future work should evaluate threshold selection and collect representative data with independent validation. The current synthetic intervention examples cannot establish effectiveness.

## 18. Testing documentation
The pytest suite covers generation, duplicate rejection, range validation, missing input imputation, database operations, predictions, risk boundaries, SHAP additivity, recommendations, simulations and report table consistency. The single-student extract is checked for record consistency. Power BI page interactions and authenticated access were not tested in Desktop or the service.

## 19. Conclusion
The project demonstrates an integrated academic prediction pipeline and produces reproducible artifacts for evaluation. The low high-risk recall limits its usefulness as an automated warning mechanism. Human review and validation on appropriate real data are necessary before practical use.

## 20. Future scope
Potential extensions include longitudinal validation, more informative academic indicators, calibration evaluation and prospective intervention studies. A production deployment would also require independently verified institutional access controls and approved handling of student records.

## 21. References
1. Lundberg, S. M. and Lee, S. I. (2017). A Unified Approach to Interpreting Model Predictions. https://arxiv.org/abs/1705.07874
2. Early Prediction of Student Learning Performance Through Data Mining: A Systematic Review. https://pubmed.ncbi.nlm.nih.gov/34297676/
3. Predicting Student Performance Using Data Mining and Learning Analytics Techniques: A Systematic Literature Review. https://www.mdpi.com/2076-3417/11/1/237
4. Scikit-learn, Cross-validation. https://scikit-learn.org/stable/modules/cross_validation.html
5. Scikit-learn, Common pitfalls and recommended practices. https://scikit-learn.org/stable/common_pitfalls.html

## 22. User manual
Follow README.md to create the Python environment and run the pipeline. Inspect reports/model_metrics.json for evaluation, reports/analytics.html for interactive charts and the SHAP PNG files for feature attribution. Use the simulation command in the README to explore hypothetical attendance changes. Follow powerbi_setup.md and powerbi/visual_guide.md to assemble the report pages. Use the supplied synthetic demo extract for student demonstrations.
