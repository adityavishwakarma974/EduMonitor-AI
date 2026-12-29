# Power BI Desktop setup

## CSV workflow

1. Run `run.py all` and `python -m powerbi.build_guide` from the project folder using the project environment.
2. Open Power BI Desktop. Choose **Get data**, then **Text/CSV**. Import the CSV files from `powerbi/data` individually.
3. Name the queries after the file stems. Set student IDs and category fields to Text, marks to Decimal Number, prediction IDs to Whole Number, and date fields to Date or Date/Time as appropriate.
4. In Model view, create the following one-to-many relationships with single-direction filtering from the first table.

| One side | Many side |
|---|---|
| Student_Summary[Student_ID] | Attendance[Student_ID] |
| Student_Summary[Student_ID] | Assessments[Student_ID] |
| Student_Summary[Student_ID] | Interventions[Student_ID] |
| Student_Summary[Student_ID] | Teacher_Feedback[Student_ID] |
| Student_Summary[Student_ID] | Academic_Trend[Student_ID] |
| Student_Summary[Prediction_ID] | Explanations[Prediction_ID] |
| Student_Summary[Prediction_ID] | Recommendations[Prediction_ID] |

Predictions and Latest_Predictions are optional history queries. Leave them disconnected for the listed visuals. The summary contains one latest prediction per student. Keep Subjects as a reference table. Sort Academic_Trend[Period] by Period_Order.

5. Select Student_Summary, choose **New measure**, and paste one expression from measures.dax at a time. Repeat for every expression. Format risk and completion rates as percentages, counts as whole numbers, and scores as decimals.
6. Create 16:9 pages and use visual_guide.md for types, fields, filters and formatting. Refer to mockups/ for placement. Add slicers for semester, course, department and section on teacher pages.
7. Create a student detail page with Student_ID in the drill-through field well. Right-click a student in the directory to verify the drill-through and return using the back button.
8. For the student demonstration, start a separate report using only the CSVs in student_demo and the relationships above where tables exist. Its records belong to one synthetic student. The extract does not provide authenticated access controls. Deployment with real records requires an independently implemented and verified institutional access-control solution.

## SQLite workflow

The database is `database/studentguard.sqlite`. SQL queries are in queries.sql. Power BI Desktop installations may require a compatible SQLite ODBC driver and a DSN for the database. Use **Get data**, **ODBC**, and select the configured data source, then choose the required views and tables. Match driver bitness to Desktop. Availability varies by installation. The CSV route avoids this driver dependency.

## Refresh

After changing records, run prediction when appropriate, then `run.py export`. In Desktop choose **Refresh** to reload the CSVs. Keep file paths stable or update the source paths in Power Query.

For scheduled refresh in Power BI Service, local CSV and SQLite sources generally require an on-premises data gateway on a machine that can reach the files. The gateway must have the corresponding driver for ODBC sources. Configure the semantic model's data source connection and refresh schedule in the service, subject to your tenant's supported connectors and licensing. Confirm a refresh in the service history. Local Desktop alone does not run scheduled refresh.

## Interpretation

The trend compares previous semester percentage with current internal marks. These are different assessments and provide a descriptive comparison. Intervention change uses only records with an after score and does not establish that the intervention caused the change. SHAP values explain model outputs relative to a background sample.
