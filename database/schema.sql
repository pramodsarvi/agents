-- Warehouse Management System Database Schema

-- Drop tables if they exist (for clean setup)
DROP TABLE IF EXISTS punch_records CASCADE;
DROP TABLE IF EXISTS employees CASCADE;
DROP TABLE IF EXISTS stores CASCADE;
DROP TABLE IF EXISTS sites CASCADE;

-- Sites table (multiple warehouse/distribution center locations)
CREATE TABLE sites (
    site_id SERIAL PRIMARY KEY,
    site_name VARCHAR(100) NOT NULL,
    site_code VARCHAR(20) UNIQUE NOT NULL,
    region VARCHAR(50),
    address VARCHAR(255),
    city VARCHAR(100),
    state VARCHAR(50),
    zip_code VARCHAR(20),
    country VARCHAR(50) DEFAULT 'USA',
    phone VARCHAR(20),
    regional_director VARCHAR(100),
    monthly_revenue DECIMAL(14, 2) DEFAULT 0,
    monthly_operating_cost DECIMAL(14, 2) DEFAULT 0,
    total_inventory_value DECIMAL(14, 2) DEFAULT 0,
    utilization_rate DECIMAL(5, 2) DEFAULT 0,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Stores/Warehouses within sites
CREATE TABLE stores (
    store_id SERIAL PRIMARY KEY,
    site_id INTEGER NOT NULL REFERENCES sites(site_id) ON DELETE CASCADE,
    store_name VARCHAR(100) NOT NULL,
    store_code VARCHAR(20) UNIQUE NOT NULL,
    store_type VARCHAR(50), -- 'warehouse', 'distribution_center', 'retail', 'fulfillment'
    capacity INTEGER, -- storage capacity in sq ft or units
    manager_name VARCHAR(100),
    monthly_revenue DECIMAL(14, 2) DEFAULT 0,
    quarterly_revenue DECIMAL(14, 2) DEFAULT 0,
    monthly_operating_cost DECIMAL(14, 2) DEFAULT 0,
    inventory_value DECIMAL(14, 2) DEFAULT 0,
    avg_order_value DECIMAL(10, 2) DEFAULT 0,
    daily_orders INTEGER DEFAULT 0,
    return_rate DECIMAL(5, 2) DEFAULT 0,
    on_time_shipment_rate DECIMAL(5, 2) DEFAULT 0,
    customer_satisfaction_score DECIMAL(4, 2) DEFAULT 0,
    is_operational BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Employees table
CREATE TABLE employees (
    employee_id SERIAL PRIMARY KEY,
    employee_code VARCHAR(20) UNIQUE NOT NULL,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    email VARCHAR(100) UNIQUE,
    phone VARCHAR(20),
    store_id INTEGER REFERENCES stores(store_id) ON DELETE SET NULL,
    site_id INTEGER REFERENCES sites(site_id) ON DELETE SET NULL,
    position VARCHAR(100), -- 'warehouse_worker', 'forklift_operator', 'supervisor', 'manager', etc.
    department VARCHAR(50), -- 'operations', 'logistics', 'inventory', 'shipping', 'receiving'
    hire_date DATE,
    employment_status VARCHAR(20) DEFAULT 'active', -- 'active', 'inactive', 'terminated', 'on_leave'
    hourly_rate DECIMAL(10, 2),
    shift VARCHAR(20), -- 'morning', 'afternoon', 'night', 'rotating'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Punch records (time tracking)
CREATE TABLE punch_records (
    punch_id SERIAL PRIMARY KEY,
    employee_id INTEGER NOT NULL REFERENCES employees(employee_id) ON DELETE CASCADE,
    store_id INTEGER NOT NULL REFERENCES stores(store_id) ON DELETE CASCADE,
    punch_in_time TIMESTAMP NOT NULL,
    punch_out_time TIMESTAMP,
    total_hours DECIMAL(5, 2),
    break_minutes INTEGER DEFAULT 0,
    overtime_hours DECIMAL(5, 2) DEFAULT 0,
    punch_date DATE NOT NULL,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT valid_punch_times CHECK (punch_out_time IS NULL OR punch_out_time > punch_in_time)
);

-- Indexes for better query performance
CREATE INDEX idx_employees_store ON employees(store_id);
CREATE INDEX idx_employees_site ON employees(site_id);
CREATE INDEX idx_employees_status ON employees(employment_status);
CREATE INDEX idx_stores_site ON stores(site_id);
CREATE INDEX idx_stores_monthly_revenue ON stores(monthly_revenue);
CREATE INDEX idx_punch_records_employee ON punch_records(employee_id);
CREATE INDEX idx_punch_records_date ON punch_records(punch_date);
CREATE INDEX idx_punch_records_store ON punch_records(store_id);

-- Trigger to automatically calculate total hours when punch_out_time is set
CREATE OR REPLACE FUNCTION calculate_work_hours()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.punch_out_time IS NOT NULL THEN
        NEW.total_hours := ROUND(
            EXTRACT(EPOCH FROM (NEW.punch_out_time - NEW.punch_in_time)) / 3600 - (COALESCE(NEW.break_minutes, 0) / 60.0),
            2
        );

        -- Calculate overtime (if worked more than 8 hours)
        IF NEW.total_hours > 8 THEN
            NEW.overtime_hours := NEW.total_hours - 8;
        END IF;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_calculate_work_hours
BEFORE INSERT OR UPDATE ON punch_records
FOR EACH ROW
EXECUTE FUNCTION calculate_work_hours();

-- View for active employees with their location details
CREATE OR REPLACE VIEW v_active_employees AS
SELECT
    e.employee_id,
    e.employee_code,
    e.first_name || ' ' || e.last_name AS full_name,
    e.email,
    e.phone,
    e.position,
    e.department,
    e.shift,
    s.store_name,
    s.store_code,
    st.site_name,
    st.site_code,
    st.city AS site_city,
    st.state AS site_state
FROM employees e
LEFT JOIN stores s ON e.store_id = s.store_id
LEFT JOIN sites st ON e.site_id = st.site_id
WHERE e.employment_status = 'active';

-- View for daily attendance summary
CREATE OR REPLACE VIEW v_daily_attendance AS
SELECT
    pr.punch_date,
    e.employee_code,
    e.first_name || ' ' || e.last_name AS employee_name,
    s.store_name,
    pr.punch_in_time,
    pr.punch_out_time,
    pr.total_hours,
    pr.overtime_hours,
    CASE
        WHEN pr.punch_out_time IS NULL THEN 'Checked In'
        ELSE 'Completed'
    END AS status
FROM punch_records pr
JOIN employees e ON pr.employee_id = e.employee_id
JOIN stores s ON pr.store_id = s.store_id
ORDER BY pr.punch_date DESC, pr.punch_in_time DESC;

-- View for store-level business performance
CREATE OR REPLACE VIEW v_store_performance AS
SELECT
    s.store_id,
    s.store_name,
    s.store_code,
    s.store_type,
    st.site_name,
    st.region,
    s.capacity,
    s.daily_orders,
    s.avg_order_value,
    s.monthly_revenue,
    s.quarterly_revenue,
    s.monthly_operating_cost,
    (s.monthly_revenue - s.monthly_operating_cost) AS monthly_profit,
    CASE
        WHEN s.monthly_revenue > 0 THEN ROUND(((s.monthly_revenue - s.monthly_operating_cost) / s.monthly_revenue) * 100, 2)
        ELSE 0
    END AS profit_margin_pct,
    s.inventory_value,
    s.return_rate,
    s.on_time_shipment_rate,
    s.customer_satisfaction_score
FROM stores s
JOIN sites st ON s.site_id = st.site_id;
