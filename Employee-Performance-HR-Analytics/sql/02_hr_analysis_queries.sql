-- =========================================
-- PROJECT: EMPLOYEE PERFORMANCE & HR ANALYTICS
-- DATABASE: hr_analytics_db
-- TABLE: hr_employee
-- TOOL: MySQL
-- =========================================

USE hr_analytics_db;
-- 1. Retrieve the total number of employees in each department.
SELECT
Department,
COUNT(*) AS total_employees
FROM hr_employee
GROUP BY Department
ORDER BY total_employees DESC;

-- 2. Find the average salary department-wise.
select department , avg(MonthlyIncome) as avg_salary
from hr_employee
group by department;

-- 3. Identify the top 10 highest-paid employees.
SELECT
    EmployeeNumber,
    Department,
    JobRole,
    JobLevel,
    MonthlyIncome
FROM hr_employee
ORDER BY MonthlyIncome DESC
LIMIT 10;

-- 4. Calculate the average years of experience by department.
select department , avg(TotalWorkingYears)
from hr_employee
group by department;

-- 5. Find employees with the highest performance rating.
SELECT
MAX(PerformanceRating) AS highest_rating
FROM hr_employee;

SELECT
    EmployeeNumber,
    Department,
    JobRole,
    PerformanceRating
FROM hr_employee
WHERE PerformanceRating = (
    SELECT MAX(PerformanceRating)
    FROM hr_employee 
);

-- 6. Count employees based on work mode (Remote, Hybrid, Office).
-- 7. Identify departments with the highest employee attrition.
SELECT Department, COUNT(*) AS total_employees_left
FROM hr_employee
WHERE Attrition = 'Yes'
GROUP BY Department
ORDER BY total_employees_left DESC;

-- 8. Rank employees based on salary within each department.
SELECT EmployeeNumber, Department, JobRole, MonthlyIncome,
RANK() OVER(
	PARTITION BY Department
	ORDER BY MonthlyIncome DESC
) AS salary_rank
FROM hr_employee;

-- 9. Find employees earning above the company average salary.
SELECT EmployeeNumber, Department, JobRole, MonthlyIncome
FROM hr_employee
WHERE MonthlyIncome > (
    SELECT AVG(MonthlyIncome)
    FROM hr_employee
)
ORDER BY MonthlyIncome DESC;

