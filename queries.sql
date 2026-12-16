-- queries.sql : the important SQL queries from the project material.
-- Run database.sql first, then try these one by one.
USE streetlight_db;

-- A. WHERE and ORDER BY
SELECT * FROM streetlights WHERE status = 'FAULTY';

SELECT * FROM complaints
WHERE status = 'OPEN'
ORDER BY reported_date DESC;

-- B. INNER JOIN - streetlights with area names
SELECT s.light_id, s.pole_number, s.light_type,
       s.location_description, s.status,
       a.area_name, a.city
FROM streetlights s
INNER JOIN areas a ON s.area_id = a.area_id;

-- C. LEFT JOIN - all areas, including areas without lights
SELECT a.area_name, s.pole_number, s.status
FROM areas a
LEFT JOIN streetlights s ON a.area_id = s.area_id;

-- D. Three-table JOIN - complaint, light and area details
SELECT c.complaint_id, c.reported_by, c.phone,
       c.issue_description, c.status AS complaint_status,
       s.pole_number, s.status AS light_status,
       a.area_name, a.city
FROM complaints c
INNER JOIN streetlights s ON c.light_id = s.light_id
INNER JOIN areas a ON s.area_id = a.area_id;

-- E. Aggregate functions and GROUP BY
SELECT status, COUNT(*) AS total_complaints
FROM complaints
GROUP BY status;

SELECT a.area_name, COUNT(s.light_id) AS total_lights
FROM areas a
LEFT JOIN streetlights s ON a.area_id = s.area_id
GROUP BY a.area_id, a.area_name;

SELECT status, COUNT(*) AS total_lights
FROM streetlights
GROUP BY status
HAVING COUNT(*) >= 1;

-- F. UPDATE and DELETE examples
UPDATE streetlights SET status = 'WORKING' WHERE light_id = 2;
UPDATE complaints SET status = 'IN_PROGRESS' WHERE complaint_id = 1;
DELETE FROM complaints WHERE complaint_id = 4;

-- Foreign-key demo (Exercise 13): this FAILS because complaints refer to light 2.
-- DELETE FROM streetlights WHERE light_id = 2;
