import reportlab

print("ReportLab version:", reportlab.Version)
print("PDF report library is ready!")


from pathlib import Path

import pandas as pd

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    Image,
    PageBreak
)

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "cleaned" / "cleaned_hr_data.csv"
CHART_DIR = BASE_DIR / "visualizations"
REPORT_DIR = BASE_DIR / "reports"

REPORT_DIR.mkdir(exist_ok=True)

PDF_PATH = REPORT_DIR / "HR_Analytics_Report.pdf"

# --------------------------------------------------
# 2. LOAD DATA
# --------------------------------------------------

df = pd.read_csv(DATA_PATH)

print("Dataset loaded successfully!")
print("Dataset shape:", df.shape)

# --------------------------------------------------
# 3. CALCULATE HR METRICS
# --------------------------------------------------

total_employees = len(df)
average_salary = df["MonthlyIncome"].mean()
highest_salary = df["MonthlyIncome"].max()
average_age = df["Age"].mean()
average_experience = df["TotalWorkingYears"].mean()

employees_left = (df["Attrition"] == "Yes").sum()
attrition_rate = employees_left / total_employees * 100

average_performance = df["PerformanceRating"].mean()

department_count = df["Department"].value_counts()

department_salary = (
    df.groupby("Department")["MonthlyIncome"]
    .mean()
    .sort_values(ascending=False)
)

attrition_summary = df.groupby("Department").agg(
    total_employees=("EmployeeNumber", "count"),
    employees_left=("Attrition", lambda x: (x == "Yes").sum())
)

attrition_summary["attrition_rate"] = (
    attrition_summary["employees_left"]
    / attrition_summary["total_employees"] * 100
)

# --------------------------------------------------
# 4. PDF DOCUMENT SETTINGS
# --------------------------------------------------

document = SimpleDocTemplate(
    str(PDF_PATH),
    pagesize=A4,
    rightMargin=40,
    leftMargin=40,
    topMargin=45,
    bottomMargin=40
)

styles = getSampleStyleSheet()

title_style = ParagraphStyle(
    "ReportTitle",
    parent=styles["Title"],
    alignment=TA_CENTER,
    fontSize=21,
    leading=26,
    textColor=colors.HexColor("#17365D"),
    spaceAfter=15
)

heading_style = ParagraphStyle(
    "SectionHeading",
    parent=styles["Heading2"],
    fontSize=15,
    textColor=colors.HexColor("#17365D"),
    spaceBefore=12,
    spaceAfter=8
)

body_style = styles["BodyText"]

story = []

# --------------------------------------------------
# 5. TITLE AND PROJECT OVERVIEW
# --------------------------------------------------

story.append(Paragraph(
    "Employee Performance &amp; HR Analytics",
    title_style
))

story.append(Paragraph(
    "A Data Analytics Project using Python, Pandas, "
    "MySQL and Data Visualization",
    ParagraphStyle(
        "Subtitle",
        parent=body_style,
        alignment=TA_CENTER,
        fontSize=11
    )
))

story.append(Spacer(1, 25))

story.append(Paragraph("1. Project Overview", heading_style))

story.append(Paragraph(
    "This project analyzes employee information to understand "
    "workforce distribution, salary patterns, employee experience, "
    "performance ratings and attrition. The objective is to convert "
    "HR data into meaningful business insights that can support "
    "better workforce decisions.",
    body_style
))

story.append(Spacer(1, 12))

story.append(Paragraph("2. Dataset Overview", heading_style))

overview_data = [
    ["Metric", "Value"],
    ["Total Employees", str(total_employees)],
    ["Total Columns", str(df.shape[1])],
    ["Missing Values", str(int(df.isnull().sum().sum()))],
    ["Duplicate Rows", str(int(df.duplicated().sum()))],
    ["Average Monthly Salary", f"{average_salary:,.2f}"],
    ["Highest Monthly Salary", f"{highest_salary:,.2f}"],
    ["Average Age", f"{average_age:.2f}"],
    ["Average Work Experience", f"{average_experience:.2f} years"],
    ["Employees with Attrition = Yes", str(employees_left)],
    ["Attrition Rate", f"{attrition_rate:.2f}%"],
    ["Average Performance Rating", f"{average_performance:.2f}"]
]

overview_table = Table(overview_data, colWidths=[3.2*inch, 2.5*inch])

overview_table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ("PADDING", (0, 0), (-1, -1), 7),
    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
    ("ROWBACKGROUNDS", (0, 1), (-1, -1),
     [colors.white, colors.HexColor("#EAF0F6")])
]))

story.append(overview_table)

# --------------------------------------------------
# 6. DATA CLEANING SUMMARY
# --------------------------------------------------

story.append(Spacer(1, 15))
story.append(Paragraph("3. Data Cleaning Summary", heading_style))

cleaning_text = (
    f"The cleaned dataset contains {len(df)} employee records "
    f"and {df.shape[1]} columns. It currently has "
    f"{int(df.isnull().sum().sum())} missing values and "
    f"{int(df.duplicated().sum())} duplicate rows. "
    "During preprocessing, constant columns were removed and "
    "text fields were standardized. Salary outliers were examined "
    "rather than automatically deleted, because high salaries may "
    "represent valid employees."
)

story.append(Paragraph(cleaning_text, body_style))

# --------------------------------------------------
# 7. DEPARTMENT ANALYSIS
# --------------------------------------------------

story.append(Paragraph("4. Department Analysis", heading_style))

department_data = [["Department", "Employees", "Average Monthly Salary"]]

for department in department_count.index:
    department_data.append([
        str(department),
        str(int(department_count[department])),
        f"{department_salary[department]:,.2f}"
    ])

department_table = Table(
    department_data,
    colWidths=[2.0*inch, 1.4*inch, 2.3*inch]
)

department_table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ("PADDING", (0, 0), (-1, -1), 7),
    ("ROWBACKGROUNDS", (0, 1), (-1, -1),
     [colors.white, colors.HexColor("#EAF0F6")])
]))

story.append(department_table)

# --------------------------------------------------
# 8. ATTRITION ANALYSIS
# --------------------------------------------------

story.append(Paragraph("5. Employee Attrition Analysis", heading_style))

attrition_data = [
    ["Department", "Total Employees", "Employees Left", "Attrition Rate"]
]

for department, row in attrition_summary.iterrows():
    attrition_data.append([
        str(department),
        str(int(row["total_employees"])),
        str(int(row["employees_left"])),
        f'{row["attrition_rate"]:.2f}%'
    ])

attrition_table = Table(
    attrition_data,
    colWidths=[1.7*inch, 1.35*inch, 1.25*inch, 1.4*inch]
)

attrition_table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ("PADDING", (0, 0), (-1, -1), 6),
    ("ROWBACKGROUNDS", (0, 1), (-1, -1),
     [colors.white, colors.HexColor("#EAF0F6")])
]))

story.append(attrition_table)

# --------------------------------------------------
# 9. STATISTICAL SUMMARY
# --------------------------------------------------

story.append(Paragraph("6. Statistical Summary", heading_style))

numeric_columns = [
    "Age",
    "MonthlyIncome",
    "TotalWorkingYears",
    "YearsAtCompany",
    "JobSatisfaction",
    "PerformanceRating"
]

summary = df[numeric_columns].describe().round(2).T

summary_data = [["Variable", "Mean", "Min", "Max"]]

for variable, row in summary.iterrows():
    summary_data.append([
        variable,
        f'{row["mean"]:.2f}',
        f'{row["min"]:.2f}',
        f'{row["max"]:.2f}'
    ])

summary_table = Table(
    summary_data,
    colWidths=[2.0*inch, 1.2*inch, 1.2*inch, 1.2*inch]
)

summary_table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ("PADDING", (0, 0), (-1, -1), 6),
    ("ROWBACKGROUNDS", (0, 1), (-1, -1),
     [colors.white, colors.HexColor("#EAF0F6")])
]))

story.append(summary_table)

# --------------------------------------------------
# 10. BUSINESS INSIGHTS
# --------------------------------------------------

story.append(Paragraph("7. Business Insights", heading_style))

largest_department = department_count.idxmax()
highest_salary_department = department_salary.idxmax()
highest_attrition_department = attrition_summary["attrition_rate"].idxmax()

insights = [
    f"The {largest_department} department has the largest "
    "number of employees.",
    f"The {highest_salary_department} department has the highest "
    "average monthly salary.",
    f"The {highest_attrition_department} department has the highest "
    "department-level attrition rate.",
    f"The overall employee attrition rate is {attrition_rate:.2f}%.",
    f"The average employee work experience is "
    f"{average_experience:.2f} years."
]

for insight in insights:
    story.append(Paragraph(f"&bull; {insight}", body_style))
    story.append(Spacer(1, 5))

# --------------------------------------------------
# 11. VISUALIZATIONS
# --------------------------------------------------

story.append(PageBreak())
story.append(Paragraph("8. HR Data Visualizations", heading_style))

chart_files = sorted(CHART_DIR.glob("*.png"))

if not chart_files:
    story.append(Paragraph(
        "No visualization images were found in the visualizations folder.",
        body_style
    ))
else:
    for index, chart_path in enumerate(chart_files, start=1):
        story.append(Paragraph(
            chart_path.stem.replace("_", " ").title(),
            styles["Heading3"]
        ))

        chart_image = Image(
            str(chart_path),
            width=6.3*inch,
            height=3.5*inch,
            kind="proportional"
        )

        story.append(chart_image)
        story.append(Spacer(1, 15))

        if index % 2 == 0 and index != len(chart_files):
            story.append(PageBreak())

# --------------------------------------------------
# 12. DATA LIMITATIONS AND CONCLUSION
# --------------------------------------------------

story.append(PageBreak())

story.append(Paragraph("9. Dataset Limitations", heading_style))

story.append(Paragraph(
    "The IBM HR dataset does not include employee names or a "
    "Work Mode field such as Remote, Hybrid or Office. EmployeeNumber "
    "is therefore used as the employee identifier. Work Mode analysis "
    "cannot be performed reliably with this dataset. The dataset also "
    "does not provide complete employee promotion history.",
    body_style
))

story.append(Spacer(1, 12))

story.append(Paragraph("10. Conclusion", heading_style))

story.append(Paragraph(
    "This analysis demonstrates how Python and SQL can be used to "
    "explore employee data, calculate HR metrics and identify "
    "workforce patterns. The findings can help HR teams investigate "
    "salary distribution, department structure, performance and "
    "employee attrition. Further analysis with additional HR data "
    "could provide deeper insights into employee retention and "
    "workforce planning.",
    body_style
))

# --------------------------------------------------
# 13. GENERATE PDF
# --------------------------------------------------

document.build(story)

print("\nPDF report generated successfully!")
print("Saved location:", PDF_PATH)
print("Charts included:", len(chart_files))
