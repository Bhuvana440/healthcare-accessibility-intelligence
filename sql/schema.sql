-- ============================================================================
-- Healthcare Accessibility & Patient Flow Intelligence
-- Relational Database Schema (MySQL / PostgreSQL compatible)
-- ============================================================================

CREATE TABLE geographic_areas (
    area_id    INT PRIMARY KEY,
    area_name  VARCHAR(120) NOT NULL,
    population INT NOT NULL,
    latitude   DECIMAL(9, 6) NOT NULL,
    longitude  DECIMAL(9, 6) NOT NULL
);

CREATE TABLE hospitals (
    hospital_id   INT PRIMARY KEY,
    hospital_name VARCHAR(150) NOT NULL,
    latitude      DECIMAL(9, 6) NOT NULL,
    longitude     DECIMAL(9, 6) NOT NULL,
    facility_type VARCHAR(50) NOT NULL, -- Tertiary Hospital, Community Clinic, Specialty Center
    bed_capacity  INT NOT NULL
);

CREATE TABLE departments (
    department_id   INT PRIMARY KEY,
    department_name VARCHAR(80) NOT NULL
);

CREATE TABLE patient_visits (
    visit_id           INT PRIMARY KEY,
    patient_id         INT NOT NULL,
    hospital_id        INT NOT NULL,
    visit_date         DATE NOT NULL,
    department_id      INT NOT NULL,
    arrival_time       DATETIME NOT NULL,
    consultation_start DATETIME NOT NULL,
    departure_time     DATETIME NOT NULL,
    visit_type         VARCHAR(30) NOT NULL, -- Regular / Emergency
    CONSTRAINT fk_pv_hosp FOREIGN KEY (hospital_id) REFERENCES hospitals(hospital_id),
    CONSTRAINT fk_pv_dept FOREIGN KEY (department_id) REFERENCES departments(department_id)
);

CREATE TABLE appointments (
    appointment_id   INT PRIMARY KEY,
    patient_id       INT NOT NULL,
    hospital_id      INT NOT NULL,
    department_id    INT NOT NULL,
    appointment_date DATE NOT NULL,
    scheduled_time   DATETIME NOT NULL,
    actual_arrival   DATETIME NULL,
    status           VARCHAR(30) NOT NULL, -- Completed / No-show / Cancelled
    CONSTRAINT fk_app_hosp FOREIGN KEY (hospital_id) REFERENCES hospitals(hospital_id),
    CONSTRAINT fk_app_dept FOREIGN KEY (department_id) REFERENCES departments(department_id)
);

CREATE INDEX idx_pv_dept_date ON patient_visits (department_id, visit_date);
CREATE INDEX idx_app_dept_status ON appointments (department_id, status);
