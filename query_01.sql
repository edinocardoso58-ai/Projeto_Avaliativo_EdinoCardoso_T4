-- Query 1: salario por departamento e cargo
-- Tabelas: EMPLOYEES (base), DEPARTMENTS e JOBS (via LEFT JOIN)
-- Filtro: so funcionarios que tem departamento
SELECT
    e.employee_id,
    e.first_name,
    e.last_name,
    e.hire_date,
    e.salary,
    d.department_id,
    d.department_name,
    j.job_id,
    j.job_title,
    j.min_salary,
    j.max_salary
FROM hr.employees e
LEFT JOIN hr.departments d ON e.department_id = d.department_id
LEFT JOIN hr.jobs j ON e.job_id = j.job_id
WHERE e.department_id IS NOT NULL
ORDER BY d.department_name, j.job_title;
