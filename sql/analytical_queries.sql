-- ============================================================================
-- SQL Analysis Queries — Healthcare Accessibility & Patient Flow
-- ============================================================================

-- 1. Average waiting time by department (minutes)
SELECT
    d.department_name AS department,
    COUNT(*) AS visit_count,
    ROUND(AVG(TIMESTAMPDIFF(MINUTE, pv.arrival_time, pv.consultation_start)), 2) AS avg_waiting_minutes
FROM patient_visits pv
JOIN departments d ON pv.department_id = d.department_id
GROUP BY d.department_id, d.department_name
ORDER BY avg_waiting_minutes DESC;

-- 2. Appointment no-show & cancellation rates by department
SELECT
    d.department_name AS department,
    COUNT(*) AS total_appointments,
    SUM(CASE WHEN a.status = 'No-show' THEN 1 ELSE 0 END) AS no_show_count,
    ROUND(100.0 * SUM(CASE WHEN a.status = 'No-show' THEN 1 ELSE 0 END) / COUNT(*), 2) AS no_show_rate,
    ROUND(100.0 * SUM(CASE WHEN a.status = 'Cancelled' THEN 1 ELSE 0 END) / COUNT(*), 2) AS cancellation_rate
FROM appointments a
JOIN departments d ON a.department_id = d.department_id
GROUP BY d.department_id, d.department_name
ORDER BY no_show_rate DESC;

-- 3. Patient arrival volume by hour of day
SELECT
    HOUR(arrival_time) AS arrival_hour,
    COUNT(*) AS patient_count
FROM patient_visits
GROUP BY HOUR(arrival_time)
ORDER BY arrival_hour;

-- 4. Hospital capacity utilization & visit load
SELECT
    h.hospital_name,
    h.facility_type,
    h.bed_capacity,
    COUNT(pv.visit_id) AS total_visits,
    ROUND(COUNT(pv.visit_id) * 1.0 / NULLIF(h.bed_capacity, 0), 2) AS visits_per_bed
FROM hospitals h
LEFT JOIN patient_visits pv ON h.hospital_id = pv.hospital_id
GROUP BY h.hospital_id, h.hospital_name, h.facility_type, h.bed_capacity
ORDER BY visits_per_bed DESC;
