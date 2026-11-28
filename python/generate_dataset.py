"""
Reproducible Dataset Generator for Healthcare Accessibility & Patient Flow Intelligence
Generates anonymized hospital operations & geographic accessibility data:
  - 10 urban/peri-urban geographic zones
  - 8 healthcare facilities (hospitals & clinics)
  - 6 clinical departments
  - 12,000 anonymized patient visits (with arrival, consultation_start, departure timestamps)
  - 9,000 scheduled appointments (Completed / No-show / Cancelled)
"""

from pathlib import Path
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

rng = np.random.default_rng(202604)

AREAS = [
    (1, "Central Core",     185000, 17.4065, 78.4772),
    (2, "West Tech Belt",   220000, 17.4483, 78.3915),
    (3, "North Cantonment", 164000, 17.4560, 78.4980),
    (4, "East Industrial",  245000, 17.4020, 78.5650),
    (5, "South Old Town",   290000, 17.3580, 78.4750),
    (6, "Southeast Outer",  210000, 17.3220, 78.5650),
    (7, "Northwest Suburb", 235000, 17.5010, 78.3900),
    (8, "Southwest Fringe", 155000, 17.3100, 78.3850),
    (9, "Northeast Ward",   178000, 17.4750, 78.5550),
    (10, "Outer Ring South",142000, 17.2850, 78.4650),
]

HOSPITALS = [
    (1, "Metro General Hospital",        17.4120, 78.4730, "Tertiary Hospital", 420),
    (2, "Westside Multi-Specialty",      17.4450, 78.3960, "Tertiary Hospital", 310),
    (3, "North Care Medical Center",     17.4520, 78.4960, "General Hospital",  220),
    (4, "Charminar Community Hospital",  17.3640, 78.4780, "General Hospital",  180),
    (5, "Kukatpally Health Hub",         17.4920, 78.3990, "Community Clinic",  110),
    (6, "East Zone Polyclinic",          17.4040, 78.5520, "Community Clinic",   85),
    (7, "Jubilee Specialty Institute",   17.4310, 78.4120, "Specialty Center",  160),
    (8, "South City Outreach Clinic",    17.3380, 78.5280, "Community Clinic",   75),
]

DEPARTMENTS = [
    (1, "General Medicine", 34.0, 0.11, 0.08, 0.28),
    (2, "Orthopedics",      48.0, 0.14, 0.09, 0.14),
    (3, "Cardiology",       42.0, 0.10, 0.07, 0.13),
    (4, "Pediatrics",       29.0, 0.13, 0.10, 0.17),
    (5, "Emergency Care",   14.0, 0.02, 0.02, 0.16),
    (6, "Dermatology",      52.0, 0.19, 0.12, 0.12),
]


def main() -> None:
    areas_df = pd.DataFrame(AREAS, columns=["area_id", "area_name", "population", "latitude", "longitude"])
    hosp_df = pd.DataFrame(HOSPITALS, columns=["hospital_id", "hospital_name", "latitude", "longitude", "facility_type", "bed_capacity"])
    dept_df = pd.DataFrame([(d[0], d[1]) for d in DEPARTMENTS], columns=["department_id", "department_name"])

    # Visits
    n_visits = 12000
    base_dates = pd.to_datetime("2025-01-01") + pd.to_timedelta(rng.integers(0, 365, size=n_visits), unit="D")
    hours = rng.choice(np.arange(8, 21), size=n_visits, p=[0.07, 0.12, 0.14, 0.13, 0.10, 0.07, 0.06, 0.07, 0.08, 0.07, 0.04, 0.03, 0.02])
    mins = rng.integers(0, 60, size=n_visits)

    hosp_weights = np.array([0.22, 0.17, 0.14, 0.15, 0.10, 0.08, 0.08, 0.06])
    dept_weights = np.array([d[5] for d in DEPARTMENTS])

    visit_rows = []
    for i in range(n_visits):
        hid = int(rng.choice(np.arange(1, 9), p=hosp_weights))
        did_idx = int(rng.choice(len(DEPARTMENTS), p=dept_weights))
        did, _, base_wait, _, _, _ = DEPARTMENTS[did_idx]
        arr = base_dates[i] + pd.Timedelta(hours=int(hours[i]), minutes=int(mins[i]))
        peak_mult = 1.32 if hours[i] in (9, 10, 11, 17) else 0.92
        hosp_mult = 1.24 if hid in (1, 4, 6) else 0.95
        vtype = "Emergency" if did == 5 or rng.random() < 0.07 else "Regular"
        wait_min = max(3, int(round(rng.lognormal(mean=np.log(base_wait * peak_mult * hosp_mult), sigma=0.45))))
        if vtype == "Emergency":
            wait_min = min(wait_min, 24)
        consult_dur = int(rng.integers(10, 35))
        consult_start = arr + pd.Timedelta(minutes=wait_min)
        depart = consult_start + pd.Timedelta(minutes=consult_dur)
        visit_rows.append({
            "visit_id": i + 1,
            "patient_id": int(rng.integers(1000, 7500)),
            "hospital_id": hid,
            "visit_date": arr.strftime("%Y-%m-%d"),
            "department_id": did,
            "arrival_time": arr.strftime("%Y-%m-%d %H:%M:%S"),
            "consultation_start": consult_start.strftime("%Y-%m-%d %H:%M:%S"),
            "departure_time": depart.strftime("%Y-%m-%d %H:%M:%S"),
            "visit_type": vtype,
        })

    visits_df = pd.DataFrame(visit_rows)

    # Appointments
    n_app = 9000
    app_dates = pd.to_datetime("2025-01-01") + pd.to_timedelta(rng.integers(0, 365, size=n_app), unit="D")
    app_rows = []
    for i in range(n_app):
        hid = int(rng.choice(np.arange(1, 9), p=hosp_weights))
        did_idx = int(rng.choice(len(DEPARTMENTS), p=dept_weights))
        did, _, _, p_noshow, p_cancel, _ = DEPARTMENTS[did_idx]
        hr = int(rng.integers(9, 19))
        sched = app_dates[i] + pd.Timedelta(hours=hr, minutes=int(rng.choice([0, 15, 30, 45])))
        r = rng.random()
        if r < p_noshow:
            status = "No-show"
            actual = ""
        elif r < p_noshow + p_cancel:
            status = "Cancelled"
            actual = ""
        else:
            status = "Completed"
            offset = int(rng.integers(-12, 25))
            actual = (sched + pd.Timedelta(minutes=offset)).strftime("%Y-%m-%d %H:%M:%S")

        app_rows.append({
            "appointment_id": i + 1,
            "patient_id": int(rng.integers(1000, 7500)),
            "hospital_id": hid,
            "department_id": did,
            "appointment_date": sched.strftime("%Y-%m-%d"),
            "scheduled_time": sched.strftime("%Y-%m-%d %H:%M:%S"),
            "actual_arrival": actual,
            "status": status,
        })

    apps_df = pd.DataFrame(app_rows)

    areas_df.to_csv(DATA_DIR / "geographic_areas.csv", index=False)
    hosp_df.to_csv(DATA_DIR / "hospitals.csv", index=False)
    dept_df.to_csv(DATA_DIR / "departments.csv", index=False)
    visits_df.to_csv(DATA_DIR / "patient_visits.csv", index=False)
    apps_df.to_csv(DATA_DIR / "appointments.csv", index=False)

    print(
        f"Generated Healthcare dataset in {DATA_DIR}:\n"
        f"  geographic_areas.csv: {len(areas_df)} rows\n"
        f"  hospitals.csv:        {len(hosp_df)} rows\n"
        f"  departments.csv:      {len(dept_df)} rows\n"
        f"  patient_visits.csv:   {len(visits_df)} rows\n"
        f"  appointments.csv:     {len(apps_df)} rows"
    )


if __name__ == "__main__":
    main()
