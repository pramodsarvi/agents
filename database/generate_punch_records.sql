-- Generate 90 days of punch records for production-grade database
-- This creates realistic attendance patterns for all active employees

-- Function to generate punch records for the last 90 days
DO $$
DECLARE
    emp RECORD;
    work_date DATE;
    days_back INTEGER;
    shift_start TIME;
    shift_end TIME;
    random_late INTEGER;
    random_early_leave INTEGER;
    random_break INTEGER;
    should_work BOOLEAN;
    overtime_chance INTEGER;
BEGIN
    -- Loop through all active employees
    FOR emp IN
        SELECT employee_id, store_id, shift, employment_status
        FROM employees
        WHERE employment_status = 'active'
    LOOP
        -- Generate records for last 90 days
        FOR days_back IN 0..89 LOOP
            work_date := CURRENT_DATE - days_back;

            -- Determine if employee should work this day (roughly 5/7 days, with some randomness)
            -- Weekend: 30% chance to work
            -- Weekday: 85% chance to work
            IF EXTRACT(DOW FROM work_date) IN (0, 6) THEN
                should_work := (RANDOM() < 0.30);
            ELSE
                should_work := (RANDOM() < 0.85);
            END IF;

            IF should_work THEN
                -- Set shift times based on employee shift
                CASE emp.shift
                    WHEN 'morning' THEN
                        shift_start := '07:00:00'::TIME;
                        shift_end := '15:30:00'::TIME;
                    WHEN 'afternoon' THEN
                        shift_start := '13:00:00'::TIME;
                        shift_end := '21:30:00'::TIME;
                    WHEN 'night' THEN
                        shift_start := '22:00:00'::TIME;
                        shift_end := '06:30:00'::TIME;
                    ELSE
                        shift_start := '07:00:00'::TIME;
                        shift_end := '15:30:00'::TIME;
                END CASE;

                -- Add some randomness
                -- Random late arrival (0-30 minutes, with 70% being on time)
                IF RANDOM() < 0.70 THEN
                    random_late := 0;
                ELSE
                    random_late := (RANDOM() * 30)::INTEGER;
                END IF;

                -- Random early/late departure (-15 to +45 minutes)
                random_early_leave := ((RANDOM() * 60) - 15)::INTEGER;

                -- Random break time (30-60 minutes)
                random_break := (30 + (RANDOM() * 30))::INTEGER;

                -- 15% chance of overtime
                overtime_chance := (RANDOM() * 100)::INTEGER;
                IF overtime_chance < 15 THEN
                    random_early_leave := random_early_leave + 60 + (RANDOM() * 120)::INTEGER;
                END IF;

                -- Only insert if not today (today's records are already in seed_data.sql)
                IF work_date < CURRENT_DATE THEN
                    -- Handle night shift date adjustment
                    IF emp.shift = 'night' THEN
                        INSERT INTO punch_records (
                            employee_id,
                            store_id,
                            punch_in_time,
                            punch_out_time,
                            punch_date,
                            break_minutes,
                            notes
                        ) VALUES (
                            emp.employee_id,
                            emp.store_id,
                            work_date + shift_start + (random_late || ' minutes')::INTERVAL,
                            work_date + INTERVAL '1 day' + shift_end + (random_early_leave || ' minutes')::INTERVAL,
                            work_date,
                            random_break,
                            CASE
                                WHEN overtime_chance < 15 THEN 'Overtime shift'
                                WHEN random_late > 15 THEN 'Late arrival'
                                ELSE 'Regular shift'
                            END
                        );
                    ELSE
                        INSERT INTO punch_records (
                            employee_id,
                            store_id,
                            punch_in_time,
                            punch_out_time,
                            punch_date,
                            break_minutes,
                            notes
                        ) VALUES (
                            emp.employee_id,
                            emp.store_id,
                            work_date + shift_start + (random_late || ' minutes')::INTERVAL,
                            work_date + shift_end + (random_early_leave || ' minutes')::INTERVAL,
                            work_date,
                            random_break,
                            CASE
                                WHEN overtime_chance < 15 THEN 'Overtime shift'
                                WHEN random_late > 15 THEN 'Late arrival'
                                ELSE 'Regular shift'
                            END
                        );
                    END IF;
                END IF;
            END IF;
        END LOOP;
    END LOOP;

    RAISE NOTICE 'Generated punch records for 90 days';
END $$;

-- Add some no-show patterns (employees who punched in but didn't punch out - system errors or early leaves)
DO $$
DECLARE
    total_records INTEGER;
    records_to_null INTEGER;
    random_record RECORD;
BEGIN
    -- Get total punch records
    SELECT COUNT(*) INTO total_records FROM punch_records;

    -- Null out 1% of punch_out_time to simulate system errors or ongoing shifts
    records_to_null := (total_records * 0.01)::INTEGER;

    FOR i IN 1..records_to_null LOOP
        -- Pick a random record from more than 2 days ago
        SELECT punch_id INTO random_record
        FROM punch_records
        WHERE punch_out_time IS NOT NULL
        AND punch_date < CURRENT_DATE - 2
        ORDER BY RANDOM()
        LIMIT 1;

        -- Only update if we found a record
        IF random_record.punch_id IS NOT NULL THEN
            UPDATE punch_records
            SET punch_out_time = NULL,
                total_hours = NULL,
                overtime_hours = NULL,
                notes = 'System error - missing punch out'
            WHERE punch_id = random_record.punch_id;
        END IF;
    END LOOP;

    RAISE NOTICE 'Added % incomplete punch records', records_to_null;
END $$;

-- Add some employee transfers (employees who worked at different stores during the 90 day period)
DO $$
DECLARE
    emp RECORD;
    transfer_date DATE;
    new_store_id INTEGER;
    original_store_id INTEGER;
BEGIN
    -- Transfer 5% of active employees to different stores within same site
    FOR emp IN
        SELECT employee_id, store_id, site_id
        FROM employees
        WHERE employment_status = 'active'
        AND RANDOM() < 0.05
        LIMIT 10
    LOOP
        original_store_id := emp.store_id;
        transfer_date := CURRENT_DATE - (30 + (RANDOM() * 40)::INTEGER);

        -- Find another store in the same site
        SELECT store_id INTO new_store_id
        FROM stores
        WHERE site_id = emp.site_id
        AND store_id != emp.store_id
        ORDER BY RANDOM()
        LIMIT 1;

        IF new_store_id IS NOT NULL THEN
            -- Update punch records before transfer date to use old store
            UPDATE punch_records
            SET store_id = original_store_id
            WHERE employee_id = emp.employee_id
            AND punch_date < transfer_date;

            -- Update employee current store
            UPDATE employees
            SET store_id = new_store_id,
                updated_at = transfer_date
            WHERE employee_id = emp.employee_id;

            RAISE NOTICE 'Transferred employee % from store % to store % on %',
                emp.employee_id, original_store_id, new_store_id, transfer_date;
        END IF;
    END LOOP;
END $$;

-- Create summary statistics
CREATE TEMPORARY TABLE punch_stats AS
SELECT
    DATE_TRUNC('month', punch_date) AS month,
    COUNT(*) AS total_punches,
    COUNT(DISTINCT employee_id) AS unique_employees,
    ROUND(AVG(total_hours), 2) AS avg_hours,
    ROUND(AVG(overtime_hours), 2) AS avg_overtime,
    COUNT(*) FILTER (WHERE punch_out_time IS NULL) AS incomplete_punches
FROM punch_records
GROUP BY DATE_TRUNC('month', punch_date)
ORDER BY month DESC;

-- Display statistics
SELECT
    TO_CHAR(month, 'YYYY-MM') AS month,
    total_punches,
    unique_employees,
    avg_hours,
    avg_overtime,
    incomplete_punches
FROM punch_stats;

-- Final summary
SELECT
    'Punch records generation complete!' AS status,
    COUNT(*) AS total_punch_records,
    MIN(punch_date) AS earliest_date,
    MAX(punch_date) AS latest_date,
    COUNT(DISTINCT employee_id) AS employees_with_records,
    COUNT(*) FILTER (WHERE punch_out_time IS NULL) AS incomplete_records,
    ROUND(AVG(total_hours), 2) AS overall_avg_hours,
    ROUND(SUM(total_hours), 2) AS total_hours_worked
FROM punch_records;

-- Store-wise attendance summary for last 30 days
SELECT
    s.store_name,
    s.store_code,
    st.site_name,
    COUNT(DISTINCT pr.employee_id) AS active_employees,
    COUNT(*) AS total_shifts,
    ROUND(AVG(pr.total_hours), 2) AS avg_shift_hours,
    SUM(pr.total_hours) AS total_hours,
    SUM(pr.overtime_hours) AS total_overtime
FROM punch_records pr
JOIN stores s ON pr.store_id = s.store_id
JOIN sites st ON s.site_id = st.site_id
WHERE pr.punch_date >= CURRENT_DATE - 30
AND pr.punch_out_time IS NOT NULL
GROUP BY s.store_id, s.store_name, s.store_code, st.site_name
ORDER BY total_hours DESC;

-- Employee attendance rate for last 90 days
CREATE TEMPORARY TABLE attendance_rates AS
SELECT
    e.employee_code,
    e.first_name || ' ' || e.last_name AS employee_name,
    e.position,
    s.store_name,
    COUNT(pr.punch_id) AS days_worked,
    ROUND((COUNT(pr.punch_id)::NUMERIC / 65) * 100, 2) AS attendance_rate,
    ROUND(AVG(pr.total_hours), 2) AS avg_daily_hours,
    SUM(pr.overtime_hours) AS total_overtime_hours
FROM employees e
LEFT JOIN punch_records pr ON e.employee_id = pr.employee_id
    AND pr.punch_date >= CURRENT_DATE - 90
    AND pr.punch_out_time IS NOT NULL
LEFT JOIN stores s ON e.store_id = s.store_id
WHERE e.employment_status = 'active'
GROUP BY e.employee_id, e.employee_code, e.first_name, e.last_name, e.position, s.store_name
ORDER BY attendance_rate DESC;

-- Show top 10 most reliable employees
SELECT
    employee_code,
    employee_name,
    position,
    store_name,
    days_worked,
    attendance_rate || '%' AS attendance_pct,
    avg_daily_hours,
    total_overtime_hours
FROM attendance_rates
WHERE days_worked >= 50
ORDER BY attendance_rate DESC, days_worked DESC
LIMIT 10;

-- Show employees with low attendance (potential issues)
SELECT
    employee_code,
    employee_name,
    position,
    store_name,
    days_worked,
    attendance_rate || '%' AS attendance_pct
FROM attendance_rates
WHERE attendance_rate < 60
ORDER BY attendance_rate ASC
LIMIT 10;

VACUUM ANALYZE punch_records;
