-- Seed Data for Warehouse Management System

-- Insert Sites (5 different locations)
INSERT INTO sites (site_name, site_code, address, city, state, zip_code, phone, is_active) VALUES
('West Coast Distribution Hub', 'WC-HUB-01', '1500 Harbor Blvd', 'Los Angeles', 'CA', '90001', '310-555-0100', true),
('East Coast Logistics Center', 'EC-LOG-01', '2800 Industrial Pkwy', 'Newark', 'NJ', '07102', '973-555-0200', true),
('Midwest Fulfillment Center', 'MW-FUL-01', '4200 Warehouse Dr', 'Chicago', 'IL', '60601', '312-555-0300', true),
('Southern Regional Hub', 'SR-HUB-01', '3600 Commerce Blvd', 'Dallas', 'TX', '75201', '214-555-0400', true),
('Pacific Northwest Center', 'PNW-CNT-01', '5100 Logistics Way', 'Seattle', 'WA', '98101', '206-555-0500', true);

-- Insert Stores (2-3 stores per site)
INSERT INTO stores (site_id, store_name, store_code, store_type, capacity, manager_name, is_operational) VALUES
-- West Coast stores
(1, 'WC Main Warehouse', 'WC-WH-001', 'warehouse', 150000, 'Sarah Johnson', true),
(1, 'WC Distribution Center', 'WC-DC-001', 'distribution_center', 80000, 'Michael Chen', true),
(1, 'WC Cold Storage', 'WC-CS-001', 'warehouse', 50000, 'David Martinez', true),

-- East Coast stores
(2, 'EC Primary Warehouse', 'EC-WH-001', 'warehouse', 200000, 'Jennifer Williams', true),
(2, 'EC Quick Ship Center', 'EC-QS-001', 'fulfillment', 60000, 'Robert Taylor', true),

-- Midwest stores
(3, 'MW Main Distribution', 'MW-DC-001', 'distribution_center', 180000, 'Amanda Brown', true),
(3, 'MW Overflow Storage', 'MW-OS-001', 'warehouse', 90000, 'Christopher Lee', true),

-- Southern stores
(4, 'SR Regional Warehouse', 'SR-WH-001', 'warehouse', 170000, 'Maria Garcia', true),
(4, 'SR Returns Processing', 'SR-RP-001', 'fulfillment', 40000, 'James Anderson', true),

-- Pacific Northwest stores
(5, 'PNW Distribution Hub', 'PNW-DH-001', 'distribution_center', 140000, 'Patricia Moore', true),
(5, 'PNW Express Fulfillment', 'PNW-EF-001', 'fulfillment', 55000, 'Daniel White', true);

-- Add business metrics for sites and stores
UPDATE sites
SET
    region = CASE
        WHEN state IN ('CA', 'WA') THEN 'West'
        WHEN state IN ('NJ') THEN 'East'
        WHEN state IN ('IL') THEN 'Midwest'
        WHEN state IN ('TX') THEN 'South'
        ELSE 'Central'
    END,
    regional_director = CASE site_id
        WHEN 1 THEN 'Olivia Carter'
        WHEN 2 THEN 'Benjamin Foster'
        WHEN 3 THEN 'Grace Simmons'
        WHEN 4 THEN 'Henry Brooks'
        WHEN 5 THEN 'Natalie Reed'
    END,
    monthly_revenue = 900000 + (site_id * 185000),
    monthly_operating_cost = 420000 + (site_id * 76000),
    total_inventory_value = 2200000 + (site_id * 315000),
    utilization_rate = 68 + (site_id * 4.2);

UPDATE stores
SET
    monthly_revenue = 180000 + (store_id * 42500),
    quarterly_revenue = (180000 + (store_id * 42500)) * 3,
    monthly_operating_cost = 92000 + (store_id * 21000),
    inventory_value = 350000 + (store_id * 87000),
    avg_order_value = 145 + (store_id * 6.5),
    daily_orders = 110 + (store_id * 14),
    return_rate = ROUND((1.8 + (store_id * 0.17))::numeric, 2),
    on_time_shipment_rate = ROUND((96.5 - (store_id * 0.28))::numeric, 2),
    customer_satisfaction_score = ROUND((4.15 + ((store_id % 4) * 0.12))::numeric, 2);

-- Insert Employees (varied positions across all stores)
INSERT INTO employees (employee_code, first_name, last_name, email, phone, store_id, site_id, position, department, hire_date, employment_status, hourly_rate, shift) VALUES
-- WC Main Warehouse (Store 1)
('EMP-001', 'John', 'Smith', 'john.smith@warehouse.com', '310-555-1001', 1, 1, 'Warehouse Manager', 'operations', '2020-03-15', 'active', 35.50, 'morning'),
('EMP-002', 'Emily', 'Davis', 'emily.davis@warehouse.com', '310-555-1002', 1, 1, 'Forklift Operator', 'operations', '2021-06-20', 'active', 22.75, 'morning'),
('EMP-003', 'Marcus', 'Johnson', 'marcus.j@warehouse.com', '310-555-1003', 1, 1, 'Warehouse Worker', 'shipping', '2022-01-10', 'active', 18.50, 'afternoon'),
('EMP-004', 'Lisa', 'Anderson', 'lisa.a@warehouse.com', '310-555-1004', 1, 1, 'Inventory Specialist', 'inventory', '2021-09-05', 'active', 24.00, 'morning'),
('EMP-005', 'Carlos', 'Rodriguez', 'carlos.r@warehouse.com', '310-555-1005', 1, 1, 'Shipping Supervisor', 'shipping', '2019-11-12', 'active', 28.50, 'night'),

-- WC Distribution Center (Store 2)
('EMP-006', 'Jessica', 'Lee', 'jessica.lee@warehouse.com', '310-555-1006', 2, 1, 'Distribution Manager', 'logistics', '2020-07-22', 'active', 38.00, 'morning'),
('EMP-007', 'Brandon', 'Wilson', 'brandon.w@warehouse.com', '310-555-1007', 2, 1, 'Order Picker', 'operations', '2022-03-14', 'active', 19.25, 'afternoon'),
('EMP-008', 'Nicole', 'Martinez', 'nicole.m@warehouse.com', '310-555-1008', 2, 1, 'Quality Control', 'operations', '2021-05-30', 'active', 23.50, 'morning'),

-- WC Cold Storage (Store 3)
('EMP-009', 'Ryan', 'Thompson', 'ryan.t@warehouse.com', '310-555-1009', 3, 1, 'Cold Storage Supervisor', 'operations', '2020-02-18', 'active', 30.00, 'morning'),
('EMP-010', 'Ashley', 'Garcia', 'ashley.g@warehouse.com', '310-555-1010', 3, 1, 'Warehouse Worker', 'operations', '2022-08-25', 'active', 20.00, 'night'),

-- EC Primary Warehouse (Store 4)
('EMP-011', 'Kevin', 'Brown', 'kevin.b@warehouse.com', '973-555-2001', 4, 2, 'Warehouse Manager', 'operations', '2019-05-10', 'active', 36.00, 'morning'),
('EMP-012', 'Michelle', 'Taylor', 'michelle.t@warehouse.com', '973-555-2002', 4, 2, 'Receiving Clerk', 'receiving', '2021-10-08', 'active', 21.50, 'morning'),
('EMP-013', 'David', 'Miller', 'david.m@warehouse.com', '973-555-2003', 4, 2, 'Forklift Operator', 'operations', '2020-12-15', 'active', 23.00, 'afternoon'),
('EMP-014', 'Sarah', 'Moore', 'sarah.m@warehouse.com', '973-555-2004', 4, 2, 'Inventory Coordinator', 'inventory', '2021-04-20', 'active', 25.75, 'morning'),
('EMP-015', 'James', 'Jackson', 'james.j@warehouse.com', '973-555-2005', 4, 2, 'Warehouse Worker', 'shipping', '2022-06-12', 'active', 19.00, 'night'),

-- EC Quick Ship Center (Store 5)
('EMP-016', 'Amanda', 'White', 'amanda.w@warehouse.com', '973-555-2006', 5, 2, 'Fulfillment Supervisor', 'operations', '2020-09-03', 'active', 29.00, 'morning'),
('EMP-017', 'Christopher', 'Harris', 'chris.h@warehouse.com', '973-555-2007', 5, 2, 'Packer', 'shipping', '2022-02-28', 'active', 17.50, 'afternoon'),

-- MW Main Distribution (Store 6)
('EMP-018', 'Elizabeth', 'Martin', 'elizabeth.m@warehouse.com', '312-555-3001', 6, 3, 'Operations Manager', 'operations', '2019-08-14', 'active', 40.00, 'morning'),
('EMP-019', 'Matthew', 'Thompson', 'matthew.t@warehouse.com', '312-555-3002', 6, 3, 'Warehouse Lead', 'operations', '2020-11-22', 'active', 26.50, 'morning'),
('EMP-020', 'Stephanie', 'Garcia', 'stephanie.g@warehouse.com', '312-555-3003', 6, 3, 'Forklift Operator', 'operations', '2021-07-19', 'active', 22.25, 'night'),
('EMP-021', 'Joshua', 'Martinez', 'joshua.m@warehouse.com', '312-555-3004', 6, 3, 'Shipping Clerk', 'shipping', '2022-04-05', 'active', 20.50, 'afternoon'),

-- MW Overflow Storage (Store 7)
('EMP-022', 'Rachel', 'Robinson', 'rachel.r@warehouse.com', '312-555-3005', 7, 3, 'Storage Coordinator', 'inventory', '2021-01-15', 'active', 24.75, 'morning'),
('EMP-023', 'Daniel', 'Lewis', 'daniel.l@warehouse.com', '312-555-3006', 7, 3, 'Warehouse Worker', 'operations', '2022-09-10', 'active', 18.75, 'afternoon'),

-- SR Regional Warehouse (Store 8)
('EMP-024', 'Jennifer', 'Walker', 'jennifer.w@warehouse.com', '214-555-4001', 8, 4, 'Warehouse Manager', 'operations', '2019-12-01', 'active', 37.50, 'morning'),
('EMP-025', 'Andrew', 'Hall', 'andrew.h@warehouse.com', '214-555-4002', 8, 4, 'Inventory Specialist', 'inventory', '2021-03-18', 'active', 24.50, 'morning'),
('EMP-026', 'Laura', 'Allen', 'laura.a@warehouse.com', '214-555-4003', 8, 4, 'Forklift Operator', 'operations', '2020-08-27', 'active', 23.25, 'afternoon'),
('EMP-027', 'Robert', 'Young', 'robert.y@warehouse.com', '214-555-4004', 8, 4, 'Receiving Supervisor', 'receiving', '2020-05-14', 'active', 27.00, 'morning'),

-- SR Returns Processing (Store 9)
('EMP-028', 'Kimberly', 'King', 'kimberly.k@warehouse.com', '214-555-4005', 9, 4, 'Returns Specialist', 'operations', '2021-11-08', 'active', 21.00, 'morning'),
('EMP-029', 'Steven', 'Wright', 'steven.w@warehouse.com', '214-555-4006', 9, 4, 'Quality Inspector', 'operations', '2022-01-20', 'active', 22.00, 'afternoon'),

-- PNW Distribution Hub (Store 10)
('EMP-030', 'Maria', 'Lopez', 'maria.l@warehouse.com', '206-555-5001', 10, 5, 'Distribution Manager', 'logistics', '2020-04-12', 'active', 39.00, 'morning'),
('EMP-031', 'Thomas', 'Hill', 'thomas.h@warehouse.com', '206-555-5002', 10, 5, 'Warehouse Lead', 'operations', '2021-08-05', 'active', 27.50, 'morning'),
('EMP-032', 'Karen', 'Scott', 'karen.s@warehouse.com', '206-555-5003', 10, 5, 'Order Picker', 'operations', '2022-05-17', 'active', 19.75, 'night'),
('EMP-033', 'Jason', 'Green', 'jason.g@warehouse.com', '206-555-5004', 10, 5, 'Shipping Coordinator', 'shipping', '2021-02-22', 'active', 25.00, 'afternoon'),

-- PNW Express Fulfillment (Store 11)
('EMP-034', 'Melissa', 'Adams', 'melissa.a@warehouse.com', '206-555-5005', 11, 5, 'Fulfillment Lead', 'operations', '2020-10-30', 'active', 28.00, 'morning'),
('EMP-035', 'Brian', 'Baker', 'brian.b@warehouse.com', '206-555-5006', 11, 5, 'Packer', 'shipping', '2022-07-08', 'active', 18.00, 'afternoon'),

-- Some inactive employees for realism
('EMP-036', 'Susan', 'Nelson', 'susan.n@warehouse.com', '310-555-1011', 1, 1, 'Warehouse Worker', 'operations', '2021-02-10', 'on_leave', 19.50, 'morning'),
('EMP-037', 'Patrick', 'Carter', 'patrick.c@warehouse.com', '973-555-2008', 4, 2, 'Forklift Operator', 'operations', '2020-06-15', 'terminated', 22.50, 'afternoon');

-- Insert Punch Records (last 30 days of data for active employees)
-- Recent complete shifts
INSERT INTO punch_records (employee_id, store_id, punch_in_time, punch_out_time, punch_date, break_minutes, notes) VALUES
-- Today's shifts (some still in progress)
(1, 1, CURRENT_DATE + TIME '07:00:00', CURRENT_DATE + TIME '15:30:00', CURRENT_DATE, 30, 'Regular shift'),
(2, 1, CURRENT_DATE + TIME '06:45:00', CURRENT_DATE + TIME '15:00:00', CURRENT_DATE, 30, 'Regular shift'),
(3, 1, CURRENT_DATE + TIME '13:00:00', NULL, CURRENT_DATE, 0, 'Currently working'),
(4, 1, CURRENT_DATE + TIME '07:15:00', CURRENT_DATE + TIME '16:00:00', CURRENT_DATE, 45, 'Regular shift'),
(5, 1, CURRENT_DATE + TIME '22:00:00', NULL, CURRENT_DATE, 0, 'Night shift in progress'),

(6, 2, CURRENT_DATE + TIME '08:00:00', CURRENT_DATE + TIME '17:00:00', CURRENT_DATE, 60, 'Regular shift'),
(7, 2, CURRENT_DATE + TIME '13:30:00', NULL, CURRENT_DATE, 0, 'Currently working'),
(8, 2, CURRENT_DATE + TIME '07:30:00', CURRENT_DATE + TIME '16:15:00', CURRENT_DATE, 45, 'Regular shift'),

(11, 4, CURRENT_DATE + TIME '07:00:00', CURRENT_DATE + TIME '16:30:00', CURRENT_DATE, 30, 'Regular shift, busy day'),
(12, 4, CURRENT_DATE + TIME '07:00:00', CURRENT_DATE + TIME '15:45:00', CURRENT_DATE, 45, 'Large shipment received'),
(13, 4, CURRENT_DATE + TIME '13:00:00', NULL, CURRENT_DATE, 0, 'Afternoon shift'),

(18, 6, CURRENT_DATE + TIME '06:30:00', CURRENT_DATE + TIME '15:00:00', CURRENT_DATE, 30, 'Early start'),
(19, 6, CURRENT_DATE + TIME '07:00:00', CURRENT_DATE + TIME '15:30:00', CURRENT_DATE, 30, 'Regular shift'),

(24, 8, CURRENT_DATE + TIME '07:30:00', CURRENT_DATE + TIME '17:00:00', CURRENT_DATE, 60, 'Regular shift'),
(25, 8, CURRENT_DATE + TIME '07:00:00', CURRENT_DATE + TIME '15:30:00', CURRENT_DATE, 30, 'Inventory count'),

(30, 10, CURRENT_DATE + TIME '08:00:00', CURRENT_DATE + TIME '17:30:00', CURRENT_DATE, 60, 'Regular shift'),
(31, 10, CURRENT_DATE + TIME '07:00:00', CURRENT_DATE + TIME '16:00:00', CURRENT_DATE, 60, 'Regular shift'),

-- Yesterday's shifts
(1, 1, CURRENT_DATE - INTERVAL '1 day' + TIME '07:00:00', CURRENT_DATE - INTERVAL '1 day' + TIME '15:30:00', CURRENT_DATE - 1, 30, 'Regular shift'),
(2, 1, CURRENT_DATE - INTERVAL '1 day' + TIME '07:00:00', CURRENT_DATE - INTERVAL '1 day' + TIME '17:30:00', CURRENT_DATE - 1, 30, 'Overtime shift'),
(3, 1, CURRENT_DATE - INTERVAL '1 day' + TIME '13:00:00', CURRENT_DATE - INTERVAL '1 day' + TIME '21:30:00', CURRENT_DATE - 1, 30, 'Regular shift'),
(4, 1, CURRENT_DATE - INTERVAL '1 day' + TIME '07:00:00', CURRENT_DATE - INTERVAL '1 day' + TIME '16:00:00', CURRENT_DATE - 1, 60, 'Regular shift'),
(5, 1, CURRENT_DATE - INTERVAL '1 day' + TIME '22:00:00', CURRENT_DATE + TIME '06:30:00', CURRENT_DATE - 1, 30, 'Night shift'),

(6, 2, CURRENT_DATE - INTERVAL '1 day' + TIME '08:00:00', CURRENT_DATE - INTERVAL '1 day' + TIME '17:00:00', CURRENT_DATE - 1, 60, 'Regular shift'),
(7, 2, CURRENT_DATE - INTERVAL '1 day' + TIME '13:00:00', CURRENT_DATE - INTERVAL '1 day' + TIME '21:30:00', CURRENT_DATE - 1, 30, 'Regular shift'),
(8, 2, CURRENT_DATE - INTERVAL '1 day' + TIME '07:00:00', CURRENT_DATE - INTERVAL '1 day' + TIME '15:30:00', CURRENT_DATE - 1, 30, 'Regular shift'),

(9, 3, CURRENT_DATE - INTERVAL '1 day' + TIME '07:00:00', CURRENT_DATE - INTERVAL '1 day' + TIME '15:30:00', CURRENT_DATE - 1, 30, 'Cold storage maintenance'),
(10, 3, CURRENT_DATE - INTERVAL '1 day' + TIME '22:00:00', CURRENT_DATE + TIME '06:30:00', CURRENT_DATE - 1, 30, 'Night shift'),

(11, 4, CURRENT_DATE - INTERVAL '1 day' + TIME '07:00:00', CURRENT_DATE - INTERVAL '1 day' + TIME '16:00:00', CURRENT_DATE - 1, 60, 'Regular shift'),
(12, 4, CURRENT_DATE - INTERVAL '1 day' + TIME '07:00:00', CURRENT_DATE - INTERVAL '1 day' + TIME '15:30:00', CURRENT_DATE - 1, 30, 'Regular shift'),
(13, 4, CURRENT_DATE - INTERVAL '1 day' + TIME '13:00:00', CURRENT_DATE - INTERVAL '1 day' + TIME '21:00:00', CURRENT_DATE - 1, 30, 'Regular shift'),
(14, 4, CURRENT_DATE - INTERVAL '1 day' + TIME '07:00:00', CURRENT_DATE - INTERVAL '1 day' + TIME '16:00:00', CURRENT_DATE - 1, 60, 'Regular shift'),
(15, 4, CURRENT_DATE - INTERVAL '1 day' + TIME '22:00:00', CURRENT_DATE + TIME '06:00:00', CURRENT_DATE - 1, 30, 'Night shift'),

(16, 5, CURRENT_DATE - INTERVAL '1 day' + TIME '07:00:00', CURRENT_DATE - INTERVAL '1 day' + TIME '15:30:00', CURRENT_DATE - 1, 30, 'Regular shift'),
(17, 5, CURRENT_DATE - INTERVAL '1 day' + TIME '13:00:00', CURRENT_DATE - INTERVAL '1 day' + TIME '21:00:00', CURRENT_DATE - 1, 30, 'Regular shift'),

-- 2 days ago
(1, 1, CURRENT_DATE - INTERVAL '2 days' + TIME '07:00:00', CURRENT_DATE - INTERVAL '2 days' + TIME '15:30:00', CURRENT_DATE - 2, 30, 'Regular shift'),
(2, 1, CURRENT_DATE - INTERVAL '2 days' + TIME '07:00:00', CURRENT_DATE - INTERVAL '2 days' + TIME '15:30:00', CURRENT_DATE - 2, 30, 'Regular shift'),
(3, 1, CURRENT_DATE - INTERVAL '2 days' + TIME '13:00:00', CURRENT_DATE - INTERVAL '2 days' + TIME '21:00:00', CURRENT_DATE - 2, 30, 'Regular shift'),
(4, 1, CURRENT_DATE - INTERVAL '2 days' + TIME '07:00:00', CURRENT_DATE - INTERVAL '2 days' + TIME '16:00:00', CURRENT_DATE - 2, 60, 'Regular shift'),

(18, 6, CURRENT_DATE - INTERVAL '2 days' + TIME '07:00:00', CURRENT_DATE - INTERVAL '2 days' + TIME '15:30:00', CURRENT_DATE - 2, 30, 'Regular shift'),
(19, 6, CURRENT_DATE - INTERVAL '2 days' + TIME '07:00:00', CURRENT_DATE - INTERVAL '2 days' + TIME '18:00:00', CURRENT_DATE - 2, 60, 'Overtime for inventory'),
(20, 6, CURRENT_DATE - INTERVAL '2 days' + TIME '22:00:00', CURRENT_DATE - INTERVAL '1 day' + TIME '06:00:00', CURRENT_DATE - 2, 30, 'Night shift'),
(21, 6, CURRENT_DATE - INTERVAL '2 days' + TIME '13:00:00', CURRENT_DATE - INTERVAL '2 days' + TIME '21:00:00', CURRENT_DATE - 2, 30, 'Regular shift'),

(24, 8, CURRENT_DATE - INTERVAL '2 days' + TIME '07:00:00', CURRENT_DATE - INTERVAL '2 days' + TIME '16:30:00', CURRENT_DATE - 2, 60, 'Regular shift'),
(25, 8, CURRENT_DATE - INTERVAL '2 days' + TIME '07:00:00', CURRENT_DATE - INTERVAL '2 days' + TIME '15:30:00', CURRENT_DATE - 2, 30, 'Regular shift'),
(26, 8, CURRENT_DATE - INTERVAL '2 days' + TIME '13:00:00', CURRENT_DATE - INTERVAL '2 days' + TIME '21:30:00', CURRENT_DATE - 2, 30, 'Regular shift'),

-- 3 days ago
(1, 1, CURRENT_DATE - INTERVAL '3 days' + TIME '07:00:00', CURRENT_DATE - INTERVAL '3 days' + TIME '15:30:00', CURRENT_DATE - 3, 30, 'Regular shift'),
(11, 4, CURRENT_DATE - INTERVAL '3 days' + TIME '07:00:00', CURRENT_DATE - INTERVAL '3 days' + TIME '16:00:00', CURRENT_DATE - 3, 60, 'Regular shift'),
(18, 6, CURRENT_DATE - INTERVAL '3 days' + TIME '07:00:00', CURRENT_DATE - INTERVAL '3 days' + TIME '15:30:00', CURRENT_DATE - 3, 30, 'Regular shift'),
(24, 8, CURRENT_DATE - INTERVAL '3 days' + TIME '07:00:00', CURRENT_DATE - INTERVAL '3 days' + TIME '16:00:00', CURRENT_DATE - 3, 60, 'Regular shift'),
(30, 10, CURRENT_DATE - INTERVAL '3 days' + TIME '08:00:00', CURRENT_DATE - INTERVAL '3 days' + TIME '17:00:00', CURRENT_DATE - 3, 60, 'Regular shift'),

-- 4 days ago
(2, 1, CURRENT_DATE - INTERVAL '4 days' + TIME '07:00:00', CURRENT_DATE - INTERVAL '4 days' + TIME '15:00:00', CURRENT_DATE - 4, 30, 'Regular shift'),
(12, 4, CURRENT_DATE - INTERVAL '4 days' + TIME '07:00:00', CURRENT_DATE - INTERVAL '4 days' + TIME '15:30:00', CURRENT_DATE - 4, 30, 'Regular shift'),
(19, 6, CURRENT_DATE - INTERVAL '4 days' + TIME '07:00:00', CURRENT_DATE - INTERVAL '4 days' + TIME '16:00:00', CURRENT_DATE - 4, 60, 'Regular shift'),
(25, 8, CURRENT_DATE - INTERVAL '4 days' + TIME '07:00:00', CURRENT_DATE - INTERVAL '4 days' + TIME '15:30:00', CURRENT_DATE - 4, 30, 'Regular shift'),
(31, 10, CURRENT_DATE - INTERVAL '4 days' + TIME '07:00:00', CURRENT_DATE - INTERVAL '4 days' + TIME '16:00:00', CURRENT_DATE - 4, 60, 'Regular shift'),

-- 5 days ago
(1, 1, CURRENT_DATE - INTERVAL '5 days' + TIME '07:00:00', CURRENT_DATE - INTERVAL '5 days' + TIME '15:30:00', CURRENT_DATE - 5, 30, 'Regular shift'),
(6, 2, CURRENT_DATE - INTERVAL '5 days' + TIME '08:00:00', CURRENT_DATE - INTERVAL '5 days' + TIME '17:00:00', CURRENT_DATE - 5, 60, 'Regular shift'),
(11, 4, CURRENT_DATE - INTERVAL '5 days' + TIME '07:00:00', CURRENT_DATE - INTERVAL '5 days' + TIME '16:00:00', CURRENT_DATE - 5, 60, 'Regular shift'),
(18, 6, CURRENT_DATE - INTERVAL '5 days' + TIME '07:00:00', CURRENT_DATE - INTERVAL '5 days' + TIME '15:30:00', CURRENT_DATE - 5, 30, 'Regular shift'),
(24, 8, CURRENT_DATE - INTERVAL '5 days' + TIME '07:00:00', CURRENT_DATE - INTERVAL '5 days' + TIME '16:30:00', CURRENT_DATE - 5, 60, 'Regular shift'),

-- 6 days ago
(2, 1, CURRENT_DATE - INTERVAL '6 days' + TIME '07:00:00', CURRENT_DATE - INTERVAL '6 days' + TIME '15:00:00', CURRENT_DATE - 6, 30, 'Regular shift'),
(7, 2, CURRENT_DATE - INTERVAL '6 days' + TIME '13:00:00', CURRENT_DATE - INTERVAL '6 days' + TIME '21:00:00', CURRENT_DATE - 6, 30, 'Regular shift'),
(13, 4, CURRENT_DATE - INTERVAL '6 days' + TIME '13:00:00', CURRENT_DATE - INTERVAL '6 days' + TIME '21:00:00', CURRENT_DATE - 6, 30, 'Regular shift'),
(20, 6, CURRENT_DATE - INTERVAL '6 days' + TIME '22:00:00', CURRENT_DATE - INTERVAL '5 days' + TIME '06:00:00', CURRENT_DATE - 6, 30, 'Night shift'),
(26, 8, CURRENT_DATE - INTERVAL '6 days' + TIME '13:00:00', CURRENT_DATE - INTERVAL '6 days' + TIME '21:00:00', CURRENT_DATE - 6, 30, 'Regular shift');

-- Display summary statistics
SELECT 'Database seeded successfully!' AS status;
SELECT COUNT(*) AS total_sites FROM sites;
SELECT COUNT(*) AS total_stores FROM stores;
SELECT COUNT(*) AS total_employees FROM employees;
SELECT COUNT(*) AS active_employees FROM employees WHERE employment_status = 'active';
SELECT COUNT(*) AS total_punch_records FROM punch_records;
SELECT COUNT(*) AS currently_checked_in FROM punch_records WHERE punch_out_time IS NULL;
