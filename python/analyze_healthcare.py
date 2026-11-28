"""
Healthcare Accessibility & Patient Flow Intelligence — Python Pipeline
Computes:
  - Waiting-time intelligence: Average, Median, 90th Percentile waiting times by department
  - Demand & hourly arrival patterns
  - Appointment performance: No-show rate & Cancellation rate
  - Geographic accessibility: Haversine distance to nearest facility & Facility Density per 10,000 residents
  - Healthcare Service Pressure Score = 0.35D + 0.35W + 0.20C + 0.10N (operational investigation score)
"""

import json
from pathlib import Path
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
OUT_DIR = BASE_DIR / "outputs"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def haversine_km(lat1: float, lon1: float, lat2: np.ndarray, lon2: np.ndarray) -> np.ndarray:
    r = 6371.0
    p1 = np.radians(lat1)
    p2 = np.radians(lat2)
    dp = np.radians(lat2 - lat1)
    dl = np.radians(lon2 - lon1)
    a = np.sin(dp / 2.0) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2.0) ** 2
    return 2.0 * r * np.arcsin(np.sqrt(a))


def min_max(s: pd.Series) -> pd.Series:
    span = s.max() - s.min()
    return (s - s.min()) / span if span else pd.Series(np.zeros(len(s)), index=s.index)


def main() -> None:
    areas = pd.read_csv(DATA_DIR / "geographic_areas.csv")
    hospitals = pd.read_csv(DATA_DIR / "hospitals.csv")
    departments = pd.read_csv(DATA_DIR / "departments.csv")
    visits = pd.read_csv(DATA_DIR / "patient_visits.csv", parse_dates=["arrival_time", "consultation_start", "departure_time"])
    apps = pd.read_csv(DATA_DIR / "appointments.csv")

    visits["wait_minutes"] = (visits["consultation_start"] - visits["arrival_time"]).dt.total_seconds() / 60.0
    visits["arrival_hour"] = visits["arrival_time"].dt.hour
    visits = visits.merge(departments, on="department_id").merge(hospitals[["hospital_id", "hospital_name", "bed_capacity"]], on="hospital_id")
    apps = apps.merge(departments, on="department_id")

    # Department waiting-time & appointment metrics
    dept_wait = (
        visits.groupby(["department_id", "department_name"], as_index=False)
        .agg(
            visit_volume=("visit_id", "count"),
            avg_wait_min=("wait_minutes", "mean"),
            median_wait_min=("wait_minutes", "median"),
            p90_wait_min=("wait_minutes", lambda s: np.percentile(s, 90)),
        )
    )

    dept_app = (
        apps.groupby("department_id", as_index=False)
        .agg(
            total_appointments=("appointment_id", "count"),
            no_shows=("status", lambda s: (s == "No-show").sum()),
            cancelled=("status", lambda s: (s == "Cancelled").sum()),
        )
    )
    dept_app["no_show_rate_pct"] = (dept_app["no_shows"] / dept_app["total_appointments"] * 100.0).round(2)
    dept_app["cancellation_rate_pct"] = (dept_app["cancelled"] / dept_app["total_appointments"] * 100.0).round(2)

    # Department operational pressure score: 0.35D + 0.35W + 0.20C + 0.10N
    dept_df = dept_wait.merge(dept_app, on="department_id")
    # Proxy capacity utilization ratio per department from visit share vs standard threshold
    dept_df["cap_util_proxy"] = dept_df["visit_volume"] / dept_df["visit_volume"].mean()
    dept_df["D_norm"] = min_max(dept_df["visit_volume"])
    dept_df["W_norm"] = min_max(dept_df["p90_wait_min"])
    dept_df["C_norm"] = min_max(dept_df["cap_util_proxy"])
    dept_df["N_norm"] = min_max(dept_df["no_show_rate_pct"])

    dept_df["PressureScore"] = (
        (0.35 * dept_df["D_norm"] + 0.35 * dept_df["W_norm"] + 0.20 * dept_df["C_norm"] + 0.10 * dept_df["N_norm"]) * 100.0
    ).round(1)
    dept_df["avg_wait_min"] = dept_df["avg_wait_min"].round(1)
    dept_df["median_wait_min"] = dept_df["median_wait_min"].round(1)
    dept_df["p90_wait_min"] = dept_df["p90_wait_min"].round(1)
    dept_df = dept_df.sort_values("PressureScore", ascending=False).reset_index(drop=True)
    dept_df.to_csv(OUT_DIR / "department_pressure.csv", index=False)

    # Hourly arrival profile
    hourly = (
        visits.groupby("arrival_hour", as_index=False)
        .agg(patient_count=("visit_id", "count"), avg_wait_min=("wait_minutes", "mean"))
        .sort_values("arrival_hour")
    )
    hourly["avg_wait_min"] = hourly["avg_wait_min"].round(1)

    # Hospital utilization
    hosp_load = (
        visits.groupby(["hospital_id", "hospital_name", "bed_capacity"], as_index=False)
        .agg(total_visits=("visit_id", "count"), avg_wait_min=("wait_minutes", "mean"))
    )
    hosp_load["visits_per_bed"] = (hosp_load["total_visits"] / hosp_load["bed_capacity"]).round(1)
    hosp_load["avg_wait_min"] = hosp_load["avg_wait_min"].round(1)
    hosp_load = hosp_load.sort_values("visits_per_bed", ascending=False)

    # Geographic accessibility per area (distance to nearest hospital & facilities within 5 km)
    geo_rows = []
    h_lats = hospitals["latitude"].values
    h_lons = hospitals["longitude"].values
    for _, row in areas.iterrows():
        dists = haversine_km(row["latitude"], row["longitude"], h_lats, h_lons)
        nearest_km = float(np.min(dists))
        within_5km = int(np.sum(dists <= 5.0))
        fac_density = round(within_5km / row["population"] * 10000.0, 3)
        access_gap = "Underserved" if nearest_km > 4.5 or within_5km == 0 else ("Moderate" if within_5km == 1 else "Well-Served")
        geo_rows.append({
            "area_id": int(row["area_id"]),
            "area_name": row["area_name"],
            "population": int(row["population"]),
            "latitude": float(row["latitude"]),
            "longitude": float(row["longitude"]),
            "nearest_hospital_km": round(nearest_km, 2),
            "facilities_within_5km": within_5km,
            "facility_density_per_10k": fac_density,
            "access_tier": access_gap,
        })

    geo_df = pd.DataFrame(geo_rows).sort_values("nearest_hospital_km", ascending=False).reset_index(drop=True)
    geo_df.to_csv(OUT_DIR / "geographic_accessibility.csv", index=False)

    overall_no_show = round(float((apps["status"] == "No-show").mean() * 100.0), 2)
    overall_cancel = round(float((apps["status"] == "Cancelled").mean() * 100.0), 2)
    total_pop = int(areas["population"].sum())
    overall_fac_density = round(len(hospitals) / total_pop * 10000.0, 3)

    payload = {
        "scope": "8 Healthcare Facilities • 10 Geographic Zones • 12,000 Patient Visits",
        "kpis": {
            "total_visits": int(len(visits)),
            "total_appointments": int(len(apps)),
            "facilities_analyzed": int(len(hospitals)),
            "avg_waiting_min": round(float(visits["wait_minutes"].mean()), 1),
            "median_waiting_min": round(float(visits["wait_minutes"].median()), 1),
            "p90_waiting_min": round(float(np.percentile(visits["wait_minutes"], 90)), 1),
            "no_show_rate_pct": overall_no_show,
            "cancellation_rate_pct": overall_cancel,
            "facility_density_per_10k": overall_fac_density,
            "underserved_areas_count": int((geo_df["access_tier"] == "Underserved").sum()),
        },
        "departments": dept_df[["department_name", "visit_volume", "avg_wait_min", "median_wait_min", "p90_wait_min", "no_show_rate_pct", "cancellation_rate_pct", "PressureScore"]].to_dict(orient="records"),
        "hourly_flow": hourly.to_dict(orient="records"),
        "hospitals": hosp_load.to_dict(orient="records"),
        "geographic_areas": geo_df.to_dict(orient="records"),
    }

    with open(OUT_DIR / "summary_metrics.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    with open(OUT_DIR / "dashboard_data.js", "w", encoding="utf-8") as f:
        f.write("window.HEALTHCARE_DASHBOARD_DATA = ")
        json.dump(payload, f, indent=2)
        f.write(";\n")

    print("Healthcare Analysis complete:")
    print("  KPIs:", payload["kpis"])


if __name__ == "__main__":
    main()
