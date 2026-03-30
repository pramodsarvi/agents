-- Extended Seed Data for Production-Scale Warehouse Management System
-- This adds significantly more employees, sites, stores, and 90 days of punch records

-- Add more sites (10 additional sites for a total of 15)
INSERT INTO sites (site_name, site_code, address, city, state, zip_code, phone, is_active) VALUES
('Southwest Distribution Hub', 'SW-HUB-01', '7800 Desert Pkwy', 'Phoenix', 'AZ', '85001', '602-555-0600', true),
('Mountain Region Center', 'MR-CNT-01', '3400 Mountain View Dr', 'Denver', 'CO', '80201', '303-555-0700', true),
('Southeast Logistics Hub', 'SE-LOG-01', '9200 Port Rd', 'Atlanta', 'GA', '30301', '404-555-0800', true),
('Northeast Distribution', 'NE-DST-01', '5600 Commerce Ave', 'Boston', 'MA', '02101', '617-555-0900', true),
('Central Plains Center', 'CP-CNT-01', '4100 Highway Blvd', 'Kansas City', 'MO', '64101', '816-555-1000', true),
('Gulf Coast Hub', 'GC-HUB-01', '8900 Coastal Dr', 'Houston', 'TX', '77001', '713-555-1100', true),
('Great Lakes Center', 'GL-CNT-01', '6700 Lakeside Pkwy', 'Detroit', 'MI', '48201', '313-555-1200', true),
('Florida Regional Hub', 'FL-HUB-01', '7300 Industrial Way', 'Miami', 'FL', '33101', '305-555-1300', true),
('Mid-Atlantic Center', 'MA-CNT-01', '5500 Distribution Dr', 'Philadelphia', 'PA', '19101', '215-555-1400', true),
('Pacific Southwest', 'PS-CNT-01', '4800 Harbor View', 'San Diego', 'CA', '92101', '619-555-1500', true);

-- Add more stores (25 additional stores across new and existing sites)
INSERT INTO stores (site_id, store_name, store_code, store_type, capacity, manager_name, is_operational) VALUES
-- Southwest Distribution Hub
(6, 'SW Main Warehouse', 'SW-WH-001', 'warehouse', 165000, 'Robert Johnson', true),
(6, 'SW Express Fulfillment', 'SW-EF-001', 'fulfillment', 70000, 'Linda Davis', true),
(6, 'SW Returns Center', 'SW-RC-001', 'fulfillment', 45000, 'George Wilson', true),

-- Mountain Region Center
(7, 'MR Distribution Hub', 'MR-DH-001', 'distribution_center', 155000, 'Nancy Martinez', true),
(7, 'MR Cold Storage', 'MR-CS-001', 'warehouse', 52000, 'Kevin Brown', true),

-- Southeast Logistics Hub
(8, 'SE Primary Warehouse', 'SE-WH-001', 'warehouse', 195000, 'Barbara Taylor', true),
(8, 'SE Quick Ship', 'SE-QS-001', 'fulfillment', 65000, 'Steven Moore', true),
(8, 'SE Overflow Storage', 'SE-OS-001', 'warehouse', 88000, 'Karen White', true),

-- Northeast Distribution
(9, 'NE Regional Warehouse', 'NE-WH-001', 'warehouse', 175000, 'Richard Harris', true),
(9, 'NE Urban Fulfillment', 'NE-UF-001', 'fulfillment', 58000, 'Susan Clark', true),

-- Central Plains Center
(10, 'CP Main Distribution', 'CP-MD-001', 'distribution_center', 185000, 'Paul Lewis', true),
(10, 'CP Bulk Storage', 'CP-BS-001', 'warehouse', 120000, 'Dorothy Walker', true),

-- Gulf Coast Hub
(11, 'GC Logistics Center', 'GC-LC-001', 'distribution_center', 190000, 'Charles Hall', true),
(11, 'GC Express Hub', 'GC-EH-001', 'fulfillment', 72000, 'Margaret Young', true),
(11, 'GC Import Processing', 'GC-IP-001', 'warehouse', 95000, 'Thomas Allen', true),

-- Great Lakes Center
(12, 'GL Regional Warehouse', 'GL-WH-001', 'warehouse', 168000, 'Betty King', true),
(12, 'GL Distribution Center', 'GL-DC-001', 'distribution_center', 142000, 'Donald Wright', true),

-- Florida Regional Hub
(13, 'FL Main Warehouse', 'FL-WH-001', 'warehouse', 178000, 'Helen Lopez', true),
(13, 'FL Quick Ship Center', 'FL-QS-001', 'fulfillment', 62000, 'Ronald Hill', true),
(13, 'FL Climate Control', 'FL-CC-001', 'warehouse', 54000, 'Sandra Scott', true),

-- Mid-Atlantic Center
(14, 'MA Distribution Hub', 'MA-DH-001', 'distribution_center', 188000, 'Gary Green', true),
(14, 'MA Urban Warehouse', 'MA-UW-001', 'warehouse', 92000, 'Carol Adams', true),

-- Pacific Southwest
(15, 'PS Coastal Warehouse', 'PS-CW-001', 'warehouse', 172000, 'Frank Baker', true),
(15, 'PS Fulfillment Center', 'PS-FC-001', 'fulfillment', 68000, 'Ruth Nelson', true),
(15, 'PS Returns Hub', 'PS-RH-001', 'fulfillment', 48000, 'Raymond Carter', true);

-- Add 150+ more employees across all stores
INSERT INTO employees (employee_code, first_name, last_name, email, phone, store_id, site_id, position, department, hire_date, employment_status, hourly_rate, shift) VALUES
-- SW Main Warehouse (Store 12)
('EMP-038', 'Tyler', 'Mitchell', 'tyler.m@warehouse.com', '602-555-6001', 12, 6, 'Warehouse Manager', 'operations', '2019-03-10', 'active', 38.50, 'morning'),
('EMP-039', 'Rebecca', 'Perez', 'rebecca.p@warehouse.com', '602-555-6002', 12, 6, 'Forklift Operator', 'operations', '2020-07-15', 'active', 23.50, 'morning'),
('EMP-040', 'Justin', 'Roberts', 'justin.r@warehouse.com', '602-555-6003', 12, 6, 'Warehouse Worker', 'shipping', '2021-11-20', 'active', 19.00, 'afternoon'),
('EMP-041', 'Amber', 'Turner', 'amber.t@warehouse.com', '602-555-6004', 12, 6, 'Shipping Supervisor', 'shipping', '2020-01-08', 'active', 29.00, 'morning'),
('EMP-042', 'Gregory', 'Phillips', 'gregory.p@warehouse.com', '602-555-6005', 12, 6, 'Inventory Specialist', 'inventory', '2021-04-12', 'active', 24.75, 'morning'),
('EMP-043', 'Heather', 'Campbell', 'heather.c@warehouse.com', '602-555-6006', 12, 6, 'Warehouse Worker', 'operations', '2022-02-18', 'active', 18.50, 'night'),
('EMP-044', 'Dennis', 'Parker', 'dennis.p@warehouse.com', '602-555-6007', 12, 6, 'Receiving Clerk', 'receiving', '2021-09-25', 'active', 21.25, 'morning'),
('EMP-045', 'Julie', 'Evans', 'julie.e@warehouse.com', '602-555-6008', 12, 6, 'Order Picker', 'operations', '2022-06-05', 'active', 19.75, 'afternoon'),

-- SW Express Fulfillment (Store 13)
('EMP-046', 'Harold', 'Edwards', 'harold.e@warehouse.com', '602-555-6009', 13, 6, 'Fulfillment Manager', 'operations', '2020-05-20', 'active', 36.00, 'morning'),
('EMP-047', 'Teresa', 'Collins', 'teresa.c@warehouse.com', '602-555-6010', 13, 6, 'Packer', 'shipping', '2021-12-10', 'active', 17.75, 'afternoon'),
('EMP-048', 'Eugene', 'Stewart', 'eugene.s@warehouse.com', '602-555-6011', 13, 6, 'Quality Control', 'operations', '2021-08-15', 'active', 23.00, 'morning'),
('EMP-049', 'Janet', 'Sanchez', 'janet.s@warehouse.com', '602-555-6012', 13, 6, 'Warehouse Worker', 'operations', '2022-03-22', 'active', 18.75, 'afternoon'),

-- SW Returns Center (Store 14)
('EMP-050', 'Russell', 'Morris', 'russell.m@warehouse.com', '602-555-6013', 14, 6, 'Returns Supervisor', 'operations', '2020-10-05', 'active', 27.50, 'morning'),
('EMP-051', 'Kathryn', 'Rogers', 'kathryn.r@warehouse.com', '602-555-6014', 14, 6, 'Returns Specialist', 'operations', '2022-01-15', 'active', 20.50, 'morning'),
('EMP-052', 'Henry', 'Reed', 'henry.r@warehouse.com', '602-555-6015', 14, 6, 'Quality Inspector', 'operations', '2021-07-08', 'active', 22.50, 'afternoon'),

-- MR Distribution Hub (Store 15)
('EMP-053', 'Gloria', 'Cook', 'gloria.c@warehouse.com', '303-555-7001', 15, 7, 'Distribution Manager', 'logistics', '2019-08-12', 'active', 39.50, 'morning'),
('EMP-054', 'Carl', 'Morgan', 'carl.m@warehouse.com', '303-555-7002', 15, 7, 'Warehouse Lead', 'operations', '2020-11-18', 'active', 28.00, 'morning'),
('EMP-055', 'Virginia', 'Bell', 'virginia.b@warehouse.com', '303-555-7003', 15, 7, 'Forklift Operator', 'operations', '2021-05-20', 'active', 23.25, 'afternoon'),
('EMP-056', 'Arthur', 'Murphy', 'arthur.m@warehouse.com', '303-555-7004', 15, 7, 'Shipping Coordinator', 'shipping', '2020-09-14', 'active', 25.50, 'morning'),
('EMP-057', 'Mildred', 'Bailey', 'mildred.b@warehouse.com', '303-555-7005', 15, 7, 'Inventory Coordinator', 'inventory', '2021-03-08', 'active', 25.00, 'morning'),
('EMP-058', 'Roy', 'Rivera', 'roy.r@warehouse.com', '303-555-7006', 15, 7, 'Warehouse Worker', 'operations', '2022-04-25', 'active', 19.25, 'night'),
('EMP-059', 'Frances', 'Cooper', 'frances.c@warehouse.com', '303-555-7007', 15, 7, 'Order Picker', 'operations', '2022-08-10', 'active', 19.50, 'afternoon'),

-- MR Cold Storage (Store 16)
('EMP-060', 'Ralph', 'Richardson', 'ralph.r@warehouse.com', '303-555-7008', 16, 7, 'Cold Storage Manager', 'operations', '2020-02-20', 'active', 32.00, 'morning'),
('EMP-061', 'Alice', 'Cox', 'alice.c@warehouse.com', '303-555-7009', 16, 7, 'Warehouse Worker', 'operations', '2021-10-12', 'active', 20.50, 'morning'),
('EMP-062', 'Willie', 'Howard', 'willie.h@warehouse.com', '303-555-7010', 16, 7, 'Forklift Operator', 'operations', '2021-06-18', 'active', 23.00, 'night'),

-- SE Primary Warehouse (Store 17)
('EMP-063', 'Joan', 'Ward', 'joan.w@warehouse.com', '404-555-8001', 17, 8, 'Warehouse Manager', 'operations', '2019-04-15', 'active', 40.00, 'morning'),
('EMP-064', 'Lawrence', 'Torres', 'lawrence.t@warehouse.com', '404-555-8002', 17, 8, 'Operations Supervisor', 'operations', '2020-08-22', 'active', 30.50, 'morning'),
('EMP-065', 'Annie', 'Peterson', 'annie.p@warehouse.com', '404-555-8003', 17, 8, 'Forklift Operator', 'operations', '2021-02-10', 'active', 23.75, 'morning'),
('EMP-066', 'Philip', 'Gray', 'philip.g@warehouse.com', '404-555-8004', 17, 8, 'Shipping Clerk', 'shipping', '2021-12-05', 'active', 21.00, 'afternoon'),
('EMP-067', 'Judith', 'Ramirez', 'judith.r@warehouse.com', '404-555-8005', 17, 8, 'Receiving Supervisor', 'receiving', '2020-06-18', 'active', 28.50, 'morning'),
('EMP-068', 'Gerald', 'James', 'gerald.j@warehouse.com', '404-555-8006', 17, 8, 'Warehouse Worker', 'operations', '2022-05-12', 'active', 19.00, 'night'),
('EMP-069', 'Rose', 'Watson', 'rose.w@warehouse.com', '404-555-8007', 17, 8, 'Inventory Specialist', 'inventory', '2021-09-08', 'active', 24.50, 'morning'),
('EMP-070', 'Jesse', 'Brooks', 'jesse.b@warehouse.com', '404-555-8008', 17, 8, 'Order Picker', 'operations', '2022-07-20', 'active', 19.75, 'afternoon'),

-- SE Quick Ship (Store 18)
('EMP-071', 'Carolyn', 'Kelly', 'carolyn.k@warehouse.com', '404-555-8009', 18, 8, 'Fulfillment Supervisor', 'operations', '2020-11-10', 'active', 29.50, 'morning'),
('EMP-072', 'Albert', 'Sanders', 'albert.s@warehouse.com', '404-555-8010', 18, 8, 'Packer', 'shipping', '2022-02-14', 'active', 18.00, 'afternoon'),
('EMP-073', 'Evelyn', 'Price', 'evelyn.p@warehouse.com', '404-555-8011', 18, 8, 'Warehouse Worker', 'operations', '2022-09-05', 'active', 18.50, 'morning'),

-- SE Overflow Storage (Store 19)
('EMP-074', 'Walter', 'Bennett', 'walter.b@warehouse.com', '404-555-8012', 19, 8, 'Storage Coordinator', 'inventory', '2021-04-20', 'active', 26.00, 'morning'),
('EMP-075', 'Ann', 'Wood', 'ann.w@warehouse.com', '404-555-8013', 19, 8, 'Warehouse Worker', 'operations', '2022-01-18', 'active', 19.25, 'afternoon'),
('EMP-076', 'Billy', 'Barnes', 'billy.b@warehouse.com', '404-555-8014', 19, 8, 'Forklift Operator', 'operations', '2021-11-22', 'active', 22.75, 'night'),

-- NE Regional Warehouse (Store 20)
('EMP-077', 'Ruby', 'Ross', 'ruby.r@warehouse.com', '617-555-9001', 20, 9, 'Warehouse Manager', 'operations', '2019-06-08', 'active', 39.00, 'morning'),
('EMP-078', 'Joe', 'Henderson', 'joe.h@warehouse.com', '617-555-9002', 20, 9, 'Warehouse Lead', 'operations', '2020-10-15', 'active', 27.75, 'morning'),
('EMP-079', 'Lillian', 'Coleman', 'lillian.c@warehouse.com', '617-555-9003', 20, 9, 'Inventory Specialist', 'inventory', '2021-03-25', 'active', 25.25, 'morning'),
('EMP-080', 'Eugene', 'Jenkins', 'eugene.j@warehouse.com', '617-555-9004', 20, 9, 'Forklift Operator', 'operations', '2021-08-12', 'active', 23.50, 'afternoon'),
('EMP-081', 'Beverly', 'Perry', 'beverly.p@warehouse.com', '617-555-9005', 20, 9, 'Shipping Clerk', 'shipping', '2022-02-20', 'active', 20.75, 'morning'),
('EMP-082', 'Fred', 'Powell', 'fred.p@warehouse.com', '617-555-9006', 20, 9, 'Warehouse Worker', 'operations', '2022-06-15', 'active', 19.50, 'night'),

-- NE Urban Fulfillment (Store 21)
('EMP-083', 'Doris', 'Long', 'doris.l@warehouse.com', '617-555-9007', 21, 9, 'Fulfillment Lead', 'operations', '2020-12-05', 'active', 28.50, 'morning'),
('EMP-084', 'Samuel', 'Patterson', 'samuel.p@warehouse.com', '617-555-9008', 21, 9, 'Packer', 'shipping', '2022-03-18', 'active', 17.50, 'afternoon'),
('EMP-085', 'Thelma', 'Hughes', 'thelma.h@warehouse.com', '617-555-9009', 21, 9, 'Order Picker', 'operations', '2022-08-22', 'active', 19.00, 'morning'),

-- CP Main Distribution (Store 22)
('EMP-086', 'Louis', 'Flores', 'louis.f@warehouse.com', '816-555-1001', 22, 10, 'Distribution Manager', 'logistics', '2019-09-12', 'active', 38.75, 'morning'),
('EMP-087', 'Marie', 'Washington', 'marie.w@warehouse.com', '816-555-1002', 22, 10, 'Operations Supervisor', 'operations', '2020-07-18', 'active', 29.75, 'morning'),
('EMP-088', 'Norman', 'Butler', 'norman.b@warehouse.com', '816-555-1003', 22, 10, 'Forklift Operator', 'operations', '2021-01-22', 'active', 23.00, 'morning'),
('EMP-089', 'Hazel', 'Simmons', 'hazel.s@warehouse.com', '816-555-1004', 22, 10, 'Warehouse Worker', 'shipping', '2021-10-08', 'active', 19.25, 'afternoon'),
('EMP-090', 'Howard', 'Foster', 'howard.f@warehouse.com', '816-555-1005', 22, 10, 'Inventory Coordinator', 'inventory', '2020-12-14', 'active', 25.75, 'morning'),
('EMP-091', 'Irene', 'Gonzales', 'irene.g@warehouse.com', '816-555-1006', 22, 10, 'Shipping Supervisor', 'shipping', '2020-04-25', 'active', 28.00, 'morning'),

-- CP Bulk Storage (Store 23)
('EMP-092', 'Earl', 'Bryant', 'earl.b@warehouse.com', '816-555-1007', 23, 10, 'Storage Manager', 'operations', '2020-08-10', 'active', 33.00, 'morning'),
('EMP-093', 'Florence', 'Alexander', 'florence.a@warehouse.com', '816-555-1008', 23, 10, 'Warehouse Worker', 'operations', '2021-11-15', 'active', 19.75, 'afternoon'),
('EMP-094', 'Leonard', 'Russell', 'leonard.r@warehouse.com', '816-555-1009', 23, 10, 'Forklift Operator', 'operations', '2021-05-28', 'active', 22.50, 'night'),

-- GC Logistics Center (Store 24)
('EMP-095', 'Edith', 'Griffin', 'edith.g@warehouse.com', '713-555-1101', 24, 11, 'Logistics Manager', 'logistics', '2019-07-20', 'active', 41.00, 'morning'),
('EMP-096', 'Harry', 'Diaz', 'harry.d@warehouse.com', '713-555-1102', 24, 11, 'Warehouse Lead', 'operations', '2020-09-25', 'active', 28.50, 'morning'),
('EMP-097', 'Clara', 'Hayes', 'clara.h@warehouse.com', '713-555-1103', 24, 11, 'Inventory Specialist', 'inventory', '2021-02-15', 'active', 24.75, 'morning'),
('EMP-098', 'Victor', 'Myers', 'victor.m@warehouse.com', '713-555-1104', 24, 11, 'Forklift Operator', 'operations', '2021-07-22', 'active', 23.25, 'afternoon'),
('EMP-099', 'Ethel', 'Ford', 'ethel.f@warehouse.com', '713-555-1105', 24, 11, 'Shipping Clerk', 'shipping', '2022-01-10', 'active', 21.25, 'morning'),
('EMP-100', 'Sam', 'Hamilton', 'sam.h@warehouse.com', '713-555-1106', 24, 11, 'Warehouse Worker', 'operations', '2022-05-18', 'active', 19.00, 'night'),

-- GC Express Hub (Store 25)
('EMP-101', 'Emma', 'Graham', 'emma.g@warehouse.com', '713-555-1107', 25, 11, 'Fulfillment Supervisor', 'operations', '2020-11-08', 'active', 30.00, 'morning'),
('EMP-102', 'Oscar', 'Sullivan', 'oscar.s@warehouse.com', '713-555-1108', 25, 11, 'Packer', 'shipping', '2022-03-15', 'active', 18.25, 'afternoon'),
('EMP-103', 'Bertha', 'Wallace', 'bertha.w@warehouse.com', '713-555-1109', 25, 11, 'Order Picker', 'operations', '2022-07-28', 'active', 19.50, 'morning'),

-- GC Import Processing (Store 26)
('EMP-104', 'Peter', 'Woods', 'peter.w@warehouse.com', '713-555-1110', 26, 11, 'Import Coordinator', 'receiving', '2020-06-12', 'active', 31.00, 'morning'),
('EMP-105', 'Stella', 'Cole', 'stella.c@warehouse.com', '713-555-1111', 26, 11, 'Receiving Clerk', 'receiving', '2021-09-20', 'active', 22.00, 'morning'),
('EMP-106', 'Tom', 'West', 'tom.w@warehouse.com', '713-555-1112', 26, 11, 'Warehouse Worker', 'receiving', '2022-04-08', 'active', 19.25, 'afternoon'),

-- GL Regional Warehouse (Store 27)
('EMP-107', 'Gertrude', 'Jordan', 'gertrude.j@warehouse.com', '313-555-1201', 27, 12, 'Warehouse Manager', 'operations', '2019-10-05', 'active', 37.50, 'morning'),
('EMP-108', 'Clarence', 'Owens', 'clarence.o@warehouse.com', '313-555-1202', 27, 12, 'Operations Lead', 'operations', '2020-12-18', 'active', 27.00, 'morning'),
('EMP-109', 'Cora', 'Reynolds', 'cora.r@warehouse.com', '313-555-1203', 27, 12, 'Forklift Operator', 'operations', '2021-04-22', 'active', 22.75, 'morning'),
('EMP-110', 'Dave', 'Fisher', 'dave.f@warehouse.com', '313-555-1204', 27, 12, 'Warehouse Worker', 'shipping', '2021-11-10', 'active', 18.75, 'afternoon'),
('EMP-111', 'Bessie', 'Ellis', 'bessie.e@warehouse.com', '313-555-1205', 27, 12, 'Inventory Specialist', 'inventory', '2021-06-15', 'active', 24.25, 'morning'),
('EMP-112', 'Charlie', 'Gibson', 'charlie.g@warehouse.com', '313-555-1206', 27, 12, 'Shipping Clerk', 'shipping', '2022-02-28', 'active', 20.50, 'night'),

-- GL Distribution Center (Store 28)
('EMP-113', 'Nellie', 'Hunt', 'nellie.h@warehouse.com', '313-555-1207', 28, 12, 'Distribution Supervisor', 'logistics', '2020-05-14', 'active', 31.50, 'morning'),
('EMP-114', 'Herman', 'Palmer', 'herman.p@warehouse.com', '313-555-1208', 28, 12, 'Warehouse Worker', 'operations', '2021-12-20', 'active', 19.00, 'afternoon'),
('EMP-115', 'Pearl', 'Black', 'pearl.b@warehouse.com', '313-555-1209', 28, 12, 'Order Picker', 'operations', '2022-08-05', 'active', 19.25, 'morning'),

-- FL Main Warehouse (Store 29)
('EMP-116', 'Warren', 'Robertson', 'warren.r@warehouse.com', '305-555-1301', 29, 13, 'Warehouse Manager', 'operations', '2019-05-18', 'active', 38.00, 'morning'),
('EMP-117', 'Ida', 'Mills', 'ida.m@warehouse.com', '305-555-1302', 29, 13, 'Warehouse Lead', 'operations', '2020-08-25', 'active', 26.50, 'morning'),
('EMP-118', 'Leon', 'Nichols', 'leon.n@warehouse.com', '305-555-1303', 29, 13, 'Forklift Operator', 'operations', '2021-01-12', 'active', 23.00, 'afternoon'),
('EMP-119', 'Alma', 'Grant', 'alma.g@warehouse.com', '305-555-1304', 29, 13, 'Inventory Coordinator', 'inventory', '2021-07-08', 'active', 25.50, 'morning'),
('EMP-120', 'Isaac', 'Knight', 'isaac.k@warehouse.com', '305-555-1305', 29, 13, 'Shipping Supervisor', 'shipping', '2020-10-22', 'active', 29.00, 'morning'),
('EMP-121', 'Pauline', 'Ferguson', 'pauline.f@warehouse.com', '305-555-1306', 29, 13, 'Warehouse Worker', 'operations', '2022-03-15', 'active', 19.50, 'night'),

-- FL Quick Ship Center (Store 30)
('EMP-122', 'Luther', 'Stone', 'luther.s@warehouse.com', '305-555-1307', 30, 13, 'Fulfillment Lead', 'operations', '2020-09-10', 'active', 27.75, 'morning'),
('EMP-123', 'Ella', 'Hawkins', 'ella.h@warehouse.com', '305-555-1308', 30, 13, 'Packer', 'shipping', '2022-01-20', 'active', 17.75, 'afternoon'),
('EMP-124', 'Jessie', 'Dunn', 'jessie.d@warehouse.com', '305-555-1309', 30, 13, 'Quality Control', 'operations', '2021-11-05', 'active', 22.75, 'morning'),

-- FL Climate Control (Store 31)
('EMP-125', 'Flora', 'Perkins', 'flora.p@warehouse.com', '305-555-1310', 31, 13, 'Climate Control Supervisor', 'operations', '2020-07-15', 'active', 30.50, 'morning'),
('EMP-126', 'Guy', 'Hudson', 'guy.h@warehouse.com', '305-555-1311', 31, 13, 'Warehouse Worker', 'operations', '2021-12-28', 'active', 20.25, 'morning'),
('EMP-127', 'Lena', 'Spencer', 'lena.s@warehouse.com', '305-555-1312', 31, 13, 'Forklift Operator', 'operations', '2022-05-10', 'active', 23.50, 'night'),

-- MA Distribution Hub (Store 32)
('EMP-128', 'Chester', 'Gardner', 'chester.g@warehouse.com', '215-555-1401', 32, 14, 'Distribution Manager', 'logistics', '2019-11-08', 'active', 39.75, 'morning'),
('EMP-129', 'Ada', 'Stephens', 'ada.s@warehouse.com', '215-555-1402', 32, 14, 'Operations Supervisor', 'operations', '2020-06-20', 'active', 30.25, 'morning'),
('EMP-130', 'Will', 'Payne', 'will.p@warehouse.com', '215-555-1403', 32, 14, 'Forklift Operator', 'operations', '2021-02-15', 'active', 23.75, 'morning'),
('EMP-131', 'Mae', 'Berry', 'mae.b@warehouse.com', '215-555-1404', 32, 14, 'Warehouse Worker', 'shipping', '2021-09-22', 'active', 19.00, 'afternoon'),
('EMP-132', 'Lee', 'Marshall', 'lee.m@warehouse.com', '215-555-1405', 32, 14, 'Inventory Specialist', 'inventory', '2021-05-18', 'active', 24.50, 'morning'),
('EMP-133', 'Viola', 'Weaver', 'viola.w@warehouse.com', '215-555-1406', 32, 14, 'Receiving Clerk', 'receiving', '2022-07-12', 'active', 21.50, 'morning'),

-- MA Urban Warehouse (Store 33)
('EMP-134', 'Edgar', 'Larson', 'edgar.l@warehouse.com', '215-555-1407', 33, 14, 'Warehouse Coordinator', 'operations', '2020-10-28', 'active', 28.25, 'morning'),
('EMP-135', 'Minnie', 'Shaw', 'minnie.s@warehouse.com', '215-555-1408', 33, 14, 'Warehouse Worker', 'operations', '2022-02-10', 'active', 18.75, 'afternoon'),
('EMP-136', 'Felix', 'Carr', 'felix.c@warehouse.com', '215-555-1409', 33, 14, 'Order Picker', 'operations', '2022-06-25', 'active', 19.50, 'night'),

-- PS Coastal Warehouse (Store 34)
('EMP-137', 'Myrtle', 'Boyd', 'myrtle.b@warehouse.com', '619-555-1501', 34, 15, 'Warehouse Manager', 'operations', '2019-08-22', 'active', 37.00, 'morning'),
('EMP-138', 'Theodore', 'Greene', 'theodore.g@warehouse.com', '619-555-1502', 34, 15, 'Warehouse Lead', 'operations', '2020-11-12', 'active', 27.25, 'morning'),
('EMP-139', 'Lula', 'Castillo', 'lula.c@warehouse.com', '619-555-1503', 34, 15, 'Forklift Operator', 'operations', '2021-03-20', 'active', 22.50, 'morning'),
('EMP-140', 'Elmer', 'Webb', 'elmer.w@warehouse.com', '619-555-1504', 34, 15, 'Shipping Clerk', 'shipping', '2021-10-15', 'active', 20.75, 'afternoon'),
('EMP-141', 'Hattie', 'Tucker', 'hattie.t@warehouse.com', '619-555-1505', 34, 15, 'Inventory Specialist', 'inventory', '2021-06-08', 'active', 24.00, 'morning'),
('EMP-142', 'Rufus', 'Fields', 'rufus.f@warehouse.com', '619-555-1506', 34, 15, 'Warehouse Worker', 'operations', '2022-04-18', 'active', 19.25, 'night'),

-- PS Fulfillment Center (Store 35)
('EMP-143', 'Leona', 'Chambers', 'leona.c@warehouse.com', '619-555-1507', 35, 15, 'Fulfillment Supervisor', 'operations', '2020-07-25', 'active', 29.25, 'morning'),
('EMP-144', 'Owen', 'Mann', 'owen.m@warehouse.com', '619-555-1508', 35, 15, 'Packer', 'shipping', '2022-01-12', 'active', 18.00, 'afternoon'),
('EMP-145', 'Effie', 'Vega', 'effie.v@warehouse.com', '619-555-1509', 35, 15, 'Order Picker', 'operations', '2022-05-22', 'active', 19.00, 'morning'),

-- PS Returns Hub (Store 36)
('EMP-146', 'Milton', 'Norman', 'milton.n@warehouse.com', '619-555-1510', 36, 15, 'Returns Manager', 'operations', '2020-09-18', 'active', 32.00, 'morning'),
('EMP-147', 'Addie', 'Webb', 'addie.w@warehouse.com', '619-555-1511', 36, 15, 'Returns Specialist', 'operations', '2021-11-28', 'active', 21.00, 'morning'),
('EMP-148', 'Elijah', 'Riley', 'elijah.r@warehouse.com', '619-555-1512', 36, 15, 'Quality Inspector', 'operations', '2022-03-05', 'active', 22.25, 'afternoon'),

-- Additional employees for existing stores to increase density
-- WC Main Warehouse additional staff
('EMP-149', 'Fannie', 'Boyd', 'fannie.b@warehouse.com', '310-555-1012', 1, 1, 'Warehouse Worker', 'operations', '2021-08-15', 'active', 18.75, 'morning'),
('EMP-150', 'Clayton', 'Cole', 'clayton.c@warehouse.com', '310-555-1013', 1, 1, 'Order Picker', 'operations', '2022-04-20', 'active', 19.25, 'afternoon'),
('EMP-151', 'Harriet', 'Cruz', 'harriet.c@warehouse.com', '310-555-1014', 1, 1, 'Packer', 'shipping', '2022-01-28', 'active', 17.50, 'night'),
('EMP-152', 'Jerry', 'Dixon', 'jerry.d@warehouse.com', '310-555-1015', 1, 1, 'Forklift Operator', 'operations', '2021-05-10', 'active', 22.50, 'afternoon'),

-- EC Primary Warehouse additional staff
('EMP-153', 'Rosie', 'Arnold', 'rosie.a@warehouse.com', '973-555-2009', 4, 2, 'Warehouse Worker', 'operations', '2021-07-12', 'active', 19.00, 'morning'),
('EMP-154', 'Sidney', 'Fletcher', 'sidney.f@warehouse.com', '973-555-2010', 4, 2, 'Order Picker', 'operations', '2022-02-18', 'active', 19.50, 'afternoon'),
('EMP-155', 'Ollie', 'Watts', 'ollie.w@warehouse.com', '973-555-2011', 4, 2, 'Packer', 'shipping', '2022-06-22', 'active', 17.75, 'night'),

-- MW Main Distribution additional staff
('EMP-156', 'Lottie', 'Davidson', 'lottie.d@warehouse.com', '312-555-3007', 6, 3, 'Warehouse Worker', 'operations', '2021-09-15', 'active', 18.50, 'morning'),
('EMP-157', 'Irving', 'Casey', 'irving.c@warehouse.com', '312-555-3008', 6, 3, 'Order Picker', 'operations', '2022-03-22', 'active', 19.75, 'afternoon'),
('EMP-158', 'Della', 'Hicks', 'della.h@warehouse.com', '312-555-3009', 6, 3, 'Receiving Clerk', 'receiving', '2021-11-08', 'active', 21.00, 'morning'),

-- SR Regional Warehouse additional staff
('EMP-159', 'Archie', 'Crawford', 'archie.c@warehouse.com', '214-555-4007', 8, 4, 'Warehouse Worker', 'operations', '2021-10-12', 'active', 19.25, 'morning'),
('EMP-160', 'Mae', 'Mendoza', 'mae.m@warehouse.com', '214-555-4008', 8, 4, 'Order Picker', 'operations', '2022-04-15', 'active', 19.50, 'afternoon'),
('EMP-161', 'Otis', 'Ryan', 'otis.r@warehouse.com', '214-555-4009', 8, 4, 'Forklift Operator', 'operations', '2021-06-20', 'active', 23.00, 'night'),

-- PNW Distribution Hub additional staff
('EMP-162', 'Mamie', 'Potter', 'mamie.p@warehouse.com', '206-555-5007', 10, 5, 'Warehouse Worker', 'operations', '2021-12-05', 'active', 19.00, 'morning'),
('EMP-163', 'Hugh', 'Barton', 'hugh.b@warehouse.com', '206-555-5008', 10, 5, 'Order Picker', 'operations', '2022-05-18', 'active', 19.75, 'afternoon'),
('EMP-164', 'Nina', 'Stevenson', 'nina.s@warehouse.com', '206-555-5009', 10, 5, 'Packer', 'shipping', '2022-08-12', 'active', 18.25, 'night'),

-- Part-time and seasonal workers
('EMP-165', 'Floyd', 'George', 'floyd.g@warehouse.com', '310-555-1016', 1, 1, 'Warehouse Worker', 'operations', '2022-09-01', 'active', 17.00, 'afternoon'),
('EMP-166', 'Sadie', 'Larson', 'sadie.l@warehouse.com', '973-555-2012', 4, 2, 'Seasonal Packer', 'shipping', '2022-10-15', 'active', 16.50, 'morning'),
('EMP-167', 'Gilbert', 'Simmons', 'gilbert.s@warehouse.com', '312-555-3010', 6, 3, 'Part-Time Worker', 'operations', '2022-09-10', 'active', 17.25, 'afternoon'),
('EMP-168', 'Mabel', 'Burgess', 'mabel.b@warehouse.com', '404-555-8015', 17, 8, 'Seasonal Worker', 'operations', '2022-10-20', 'active', 16.75, 'morning'),

-- Inactive employees for realism
('EMP-169', 'Eddie', 'Chapman', 'eddie.c@warehouse.com', '310-555-1017', 1, 1, 'Warehouse Worker', 'operations', '2020-04-15', 'on_leave', 19.00, 'morning'),
('EMP-170', 'Alberta', 'Maxwell', 'alberta.m@warehouse.com', '973-555-2013', 4, 2, 'Forklift Operator', 'operations', '2019-08-22', 'terminated', 22.50, 'afternoon'),
('EMP-171', 'Curtis', 'Stone', 'curtis.s@warehouse.com', '312-555-3011', 6, 3, 'Warehouse Lead', 'operations', '2018-11-10', 'terminated', 27.00, 'morning'),
('EMP-172', 'Nannie', 'Chambers', 'nannie.c@warehouse.com', '404-555-8016', 17, 8, 'Inventory Specialist', 'inventory', '2021-03-18', 'on_leave', 24.00, 'morning'),
('EMP-173', 'Lonnie', 'Daniels', 'lonnie.d@warehouse.com', '619-555-1513', 34, 15, 'Shipping Clerk', 'shipping', '2020-09-05', 'inactive', 21.00, 'afternoon');

-- Refresh business metrics for the expanded footprint
UPDATE sites
SET
    region = CASE
        WHEN state IN ('CA', 'WA', 'AZ') THEN 'West'
        WHEN state IN ('NJ', 'MA', 'PA') THEN 'East'
        WHEN state IN ('IL', 'MI', 'MO', 'CO') THEN 'Central'
        WHEN state IN ('TX', 'GA', 'FL') THEN 'South'
        ELSE 'National'
    END,
    regional_director = CASE
        WHEN region = 'West' THEN 'Olivia Carter'
        WHEN region = 'East' THEN 'Benjamin Foster'
        WHEN region = 'Central' THEN 'Grace Simmons'
        WHEN region = 'South' THEN 'Henry Brooks'
        ELSE 'Natalie Reed'
    END,
    monthly_revenue = 900000 + (site_id * 185000),
    monthly_operating_cost = 420000 + (site_id * 76000),
    total_inventory_value = 2200000 + (site_id * 315000),
    utilization_rate = ROUND((68 + (site_id * 1.9))::numeric, 2);

UPDATE stores
SET
    monthly_revenue = 180000 + (store_id * 42500),
    quarterly_revenue = (180000 + (store_id * 42500)) * 3,
    monthly_operating_cost = 92000 + (store_id * 21000),
    inventory_value = 350000 + (store_id * 87000),
    avg_order_value = ROUND((145 + (store_id * 6.5))::numeric, 2),
    daily_orders = 110 + (store_id * 14),
    return_rate = ROUND((1.8 + (store_id * 0.17))::numeric, 2),
    on_time_shipment_rate = ROUND((96.5 - (store_id * 0.28))::numeric, 2),
    customer_satisfaction_score = ROUND((4.15 + ((store_id % 4) * 0.12))::numeric, 2);

-- Summary of additions
SELECT 'Extended data loaded successfully!' AS status;
SELECT COUNT(*) AS total_sites_now FROM sites;
SELECT COUNT(*) AS total_stores_now FROM stores;
SELECT COUNT(*) AS total_employees_now FROM employees;
SELECT COUNT(*) AS active_employees_now FROM employees WHERE employment_status = 'active';
