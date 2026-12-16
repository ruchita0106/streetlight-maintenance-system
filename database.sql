-- database.sql : database, tables and sample data
-- Run this ONCE in MySQL Workbench (or the mysql command-line client).
-- Re-running it is safe: the tables are dropped and recreated.

CREATE DATABASE IF NOT EXISTS streetlight_db;
USE streetlight_db;

DROP TABLE IF EXISTS complaints;
DROP TABLE IF EXISTS streetlights;
DROP TABLE IF EXISTS areas;

CREATE TABLE areas (
    area_id INT PRIMARY KEY AUTO_INCREMENT,
    area_name VARCHAR(100) NOT NULL UNIQUE,
    city VARCHAR(100) NOT NULL,
    pin_code VARCHAR(10) NOT NULL,
    registration_date DATE NOT NULL
);

CREATE TABLE streetlights (
    light_id INT PRIMARY KEY AUTO_INCREMENT,
    area_id INT NOT NULL,
    pole_number VARCHAR(30) NOT NULL UNIQUE,
    light_type VARCHAR(30) NOT NULL,
    location_description VARCHAR(200) NOT NULL,
    installation_date DATE NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'WORKING',
    CONSTRAINT fk_streetlight_area
        FOREIGN KEY (area_id) REFERENCES areas(area_id),
    CONSTRAINT chk_light_status
        CHECK (status IN ('WORKING', 'FAULTY', 'UNDER_REPAIR'))
);

CREATE TABLE complaints (
    complaint_id INT PRIMARY KEY AUTO_INCREMENT,
    light_id INT NOT NULL,
    reported_by VARCHAR(100) NOT NULL,
    phone VARCHAR(15) NOT NULL,
    issue_description VARCHAR(300) NOT NULL,
    reported_date DATE NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'OPEN',
    CONSTRAINT fk_complaint_light
        FOREIGN KEY (light_id) REFERENCES streetlights(light_id),
    CONSTRAINT chk_complaint_status
        CHECK (status IN ('OPEN', 'IN_PROGRESS', 'RESOLVED', 'CLOSED'))
);

-- ---------------- sample data (areas across India) ----------------
INSERT INTO areas (area_name, city, pin_code, registration_date) VALUES
('Connaught Place', 'New Delhi', '110001', '2026-01-05'),
('Bandra West', 'Mumbai', '400050', '2026-01-06'),
('Koramangala', 'Bengaluru', '560034', '2026-01-07'),
('T. Nagar', 'Chennai', '600017', '2026-01-08'),
('Banjara Hills', 'Hyderabad', '500034', '2026-01-09');

INSERT INTO streetlights
    (area_id, pole_number, light_type, location_description,
     installation_date, status)
VALUES
(1, 'CP-001', 'LED',   'Near Rajiv Chowk Metro Station', '2025-06-01', 'WORKING'),
(1, 'CP-002', 'LED',   'Near Janpath Market',            '2025-06-02', 'FAULTY'),
(2, 'BW-001', 'SOLAR', 'Near Bandra Railway Station',    '2025-07-01', 'WORKING'),
(3, 'KR-001', 'LED',   'Near Forum Mall',                '2025-07-02', 'FAULTY'),
(4, 'TN-001', 'LED',   'Near Panagal Park',              '2025-08-01', 'WORKING'),
(5, 'BH-001', 'SOLAR', 'Near KBR Park Entrance',         '2025-08-02', 'UNDER_REPAIR');

INSERT INTO complaints
    (light_id, reported_by, phone, issue_description, reported_date, status)
VALUES
(2, 'Rahul Sharma', '9876543210', 'Streetlight is not working',          '2026-01-10', 'OPEN'),
(4, 'Priya Nair',   '9876543211', 'Light is flickering',                 '2026-01-11', 'IN_PROGRESS'),
(2, 'Amit Patil',   '9876543212', 'Darkness near Janpath Market',        '2026-01-12', 'RESOLVED'),
(6, 'Sneha Reddy',  '9876543213', 'Solar streetlight not working',       '2026-01-13', 'OPEN');

-- verify
SELECT * FROM areas;
SELECT * FROM streetlights;
SELECT * FROM complaints;
