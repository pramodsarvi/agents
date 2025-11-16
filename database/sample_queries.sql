-- Sample Queries for Warehouse Management System
-- Use these queries to interact with your warehouse chatbot

-- ==========================================
-- EMPLOYEE QUERIES
-- ==========================================

-- Get all active employees
SELECT * FROM v_active_employees;

-- Find employees by position
SELECT employee_code, full_name, position, store_name
FROM v_active_employees
WHERE position LIKE '%Forklift%';

-- Get employees by department
SELECT department, COUNT(*) as employee_count
FROM employees
WHERE employment_status = 'active'
GROUP BY department
ORDER BY employee_count DESC;

-- Find employees at a specific site
SELECT e.employee_code, e.first_name, e.last_name, e.position, s.store_name
FROM employees e
JOIN stores s ON e.store_id = s.store_id
JOIN sites st ON e.site_id = st.site_id
WHERE st.site_code = 'WC-HUB-01'
AND e.employment_status = 'active';

-- Get employee details with contact info
SELECT employee_code, first_name, last_name, email, phone, position
FROM employees
WHERE employee_code = 'EMP-001';

-- ==========================================
-- ATTENDANCE & TIME TRACKING QUERIES
-- ==========================================

-- Get today's attendance
SELECT * FROM v_daily_attendance
WHERE punch_date = CURRENT_DATE;

-- Find who is currently checked in
SELECT
    e.employee_code,
    e.first_name || ' ' || e.last_name AS employee_name,
    s.store_name,
    pr.punch_in_time,
    EXTRACT(HOUR FROM (CURRENT_TIMESTAMP - pr.punch_in_time)) AS hours_worked_so_far
FROM punch_records pr
JOIN employees e ON pr.employee_id = e.employee_id
JOIN stores s ON pr.store_id = s.store_id
WHERE pr.punch_out_time IS NULL
ORDER BY pr.punch_in_time;

-- Get attendance for a specific employee (last 7 days)
SELECT
    punch_date,
    punch_in_time,
    punch_out_time,
    total_hours,
    overtime_hours,
    notes
FROM punch_records
WHERE employee_id = (SELECT employee_id FROM employees WHERE employee_code = 'EMP-001')
AND punch_date >= CURRENT_DATE - INTERVAL '7 days'
ORDER BY punch_date DESC;

-- Calculate total hours worked by employee this week
SELECT
    e.employee_code,
    e.first_name || ' ' || e.last_name AS employee_name,
    SUM(pr.total_hours) AS total_hours,
    SUM(pr.overtime_hours) AS total_overtime,
    COUNT(*) AS days_worked
FROM employees e
JOIN punch_records pr ON e.employee_id = pr.employee_id
WHERE pr.punch_date >= CURRENT_DATE - INTERVAL '7 days'
AND pr.punch_out_time IS NOT NULL
GROUP BY e.employee_id, e.employee_code, e.first_name, e.last_name
ORDER BY total_hours DESC;

-- Find employees who worked overtime yesterday
SELECT
    e.employee_code,
    e.first_name || ' ' || e.last_name AS employee_name,
    pr.total_hours,
    pr.overtime_hours,
    s.store_name
FROM punch_records pr
JOIN employees e ON pr.employee_id = e.employee_id
JOIN stores s ON pr.store_id = s.store_id
WHERE pr.punch_date = CURRENT_DATE - INTERVAL '1 day'
AND pr.overtime_hours > 0
ORDER BY pr.overtime_hours DESC;

-- Daily attendance summary by store
SELECT
    s.store_name,
    COUNT(*) AS total_employees_worked,
    ROUND(AVG(pr.total_hours), 2) AS avg_hours,
    SUM(pr.overtime_hours) AS total_overtime_hours
FROM punch_records pr
JOIN stores s ON pr.store_id = s.store_id
WHERE pr.punch_date = CURRENT_DATE - INTERVAL '1 day'
AND pr.punch_out_time IS NOT NULL
GROUP BY s.store_name
ORDER BY total_employees_worked DESC;

-- ==========================================
-- SITE & STORE QUERIES
-- ==========================================

-- Get all sites and their stores
SELECT
    st.site_name,
    st.city,
    st.state,
    s.store_name,
    s.store_type,
    s.capacity,
    s.manager_name
FROM sites st
LEFT JOIN stores s ON st.site_id = s.site_id
WHERE st.is_active = true
ORDER BY st.site_name, s.store_name;

-- Count employees by site
SELECT
    st.site_name,
    st.city,
    COUNT(e.employee_id) AS employee_count
FROM sites st
LEFT JOIN employees e ON st.site_id = e.site_id
WHERE e.employment_status = 'active'
GROUP BY st.site_id, st.site_name, st.city
ORDER BY employee_count DESC;

-- Get store capacity utilization (assuming 1 employee per 1000 sq ft)
SELECT
    s.store_name,
    s.capacity AS capacity_sqft,
    COUNT(e.employee_id) AS current_employees,
    s.capacity / 1000 AS recommended_employees,
    CASE
        WHEN COUNT(e.employee_id) < s.capacity / 1000 THEN 'Understaffed'
        WHEN COUNT(e.employee_id) > s.capacity / 800 THEN 'Overstaffed'
        ELSE 'Adequately Staffed'
    END AS staffing_status
FROM stores s
LEFT JOIN employees e ON s.store_id = e.store_id AND e.employment_status = 'active'
GROUP BY s.store_id, s.store_name, s.capacity
ORDER BY s.store_name;

-- ==========================================
-- ANALYTICS & REPORTING QUERIES
-- ==========================================

-- Weekly labor cost analysis
SELECT
    s.store_name,
    COUNT(DISTINCT pr.employee_id) AS unique_employees,
    SUM(pr.total_hours) AS total_hours,
    ROUND(AVG(e.hourly_rate * pr.total_hours), 2) AS avg_daily_cost,
    ROUND(SUM(e.hourly_rate * pr.total_hours), 2) AS total_labor_cost
FROM punch_records pr
JOIN employees e ON pr.employee_id = e.employee_id
JOIN stores s ON pr.store_id = s.store_id
WHERE pr.punch_date >= CURRENT_DATE - INTERVAL '7 days'
AND pr.punch_out_time IS NOT NULL
GROUP BY s.store_id, s.store_name
ORDER BY total_labor_cost DESC;

-- Employee shift distribution
SELECT
    shift,
    COUNT(*) AS employee_count,
    ROUND(AVG(hourly_rate), 2) AS avg_hourly_rate
FROM employees
WHERE employment_status = 'active'
GROUP BY shift
ORDER BY employee_count DESC;

-- Departments by employee count and average pay
SELECT
    department,
    COUNT(*) AS employee_count,
    ROUND(AVG(hourly_rate), 2) AS avg_hourly_rate,
    MIN(hourly_rate) AS min_rate,
    MAX(hourly_rate) AS max_rate
FROM employees
WHERE employment_status = 'active'
GROUP BY department
ORDER BY employee_count DESC;

-- Busiest times by punch-in patterns
SELECT
    EXTRACT(HOUR FROM punch_in_time) AS hour_of_day,
    COUNT(*) AS punch_ins,
    ROUND(AVG(total_hours), 2) AS avg_shift_length
FROM punch_records
WHERE punch_date >= CURRENT_DATE - INTERVAL '7 days'
GROUP BY EXTRACT(HOUR FROM punch_in_time)
ORDER BY hour_of_day;

-- ==========================================
-- CHATBOT USEFUL QUERIES
-- ==========================================

-- Search employee by name (for chatbot)
SELECT
    employee_code,
    first_name || ' ' || last_name AS full_name,
    position,
    store_name,
    site_name,
    phone,
    email
FROM v_active_employees
WHERE LOWER(first_name || ' ' || last_name) LIKE LOWER('%John%');

-- Get current shift workers at a store
SELECT
    e.employee_code,
    e.first_name || ' ' || e.last_name AS employee_name,
    e.position,
    pr.punch_in_time,
    CASE
        WHEN pr.punch_out_time IS NULL THEN 'Currently Working'
        ELSE 'Shift Completed'
    END AS status
FROM punch_records pr
JOIN employees e ON pr.employee_id = e.employee_id
WHERE pr.punch_date = CURRENT_DATE
AND pr.store_id = (SELECT store_id FROM stores WHERE store_code = 'WC-WH-001')
ORDER BY pr.punch_in_time;

-- Find late punch-ins (after scheduled time + 15 min grace period)
SELECT
    e.employee_code,
    e.first_name || ' ' || e.last_name AS employee_name,
    e.shift,
    pr.punch_in_time,
    CASE e.shift
        WHEN 'morning' THEN '07:00:00'
        WHEN 'afternoon' THEN '13:00:00'
        WHEN 'night' THEN '22:00:00'
    END AS scheduled_time,
    pr.punch_in_time::TIME - CASE e.shift
        WHEN 'morning' THEN '07:15:00'::TIME
        WHEN 'afternoon' THEN '13:15:00'::TIME
        WHEN 'night' THEN '22:15:00'::TIME
    END AS minutes_late
FROM punch_records pr
JOIN employees e ON pr.employee_id = e.employee_id
WHERE pr.punch_date = CURRENT_DATE
AND (
    (e.shift = 'morning' AND pr.punch_in_time::TIME > '07:15:00'::TIME) OR
    (e.shift = 'afternoon' AND pr.punch_in_time::TIME > '13:15:00'::TIME) OR
    (e.shift = 'night' AND pr.punch_in_time::TIME > '22:15:00'::TIME)
)
ORDER BY minutes_late DESC;

-- Monthly attendance rate by employee
SELECT
    e.employee_code,
    e.first_name || ' ' || e.last_name AS employee_name,
    COUNT(pr.punch_id) AS days_worked,
    ROUND((COUNT(pr.punch_id)::NUMERIC / 22) * 100, 2) AS attendance_rate_percent
FROM employees e
LEFT JOIN punch_records pr ON e.employee_id = pr.employee_id
    AND pr.punch_date >= CURRENT_DATE - INTERVAL '30 days'
    AND pr.punch_out_time IS NOT NULL
WHERE e.employment_status = 'active'
GROUP BY e.employee_id, e.employee_code, e.first_name, e.last_name
ORDER BY attendance_rate_percent DESC;
