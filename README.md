# Healthcare Accessibility & Patient Waiting-Time Intelligence

> **GitHub Repository Description:**  
> `Operational healthcare analytics measuring patient wait percentiles (p90), appointment no-shows, spatial facility access, and department pressure.`

An operational healthcare analytics project evaluating patient waiting times, appointment reliability, capacity utilization, geographic facility access, and a **Healthcare Service Pressure Score** across `8` facilities, `6` departments, `10` geographic zones, `12,000` visits, and `9,000` appointments.

## Tech Stack
- **Database**: MySQL / PostgreSQL (`patient_visits`, `appointments`, `hospitals`, `departments`, `geographic_areas`)
- **Python**: Pandas, NumPy (percentile benchmarking, Haversine spatial distances, composite pressure scoring)
- **BI & Dashboard**: Power BI DAX measures + 5-page operations & accessibility dashboard

## Project Structure
- `sql/schema.sql` — 5-table relational schema for hospital visits, appointments, facilities, departments, and geographic zones.
- `sql/analytical_queries.sql` — Department waiting times (`TIMESTAMPDIFF`), appointment no-show/cancellation rates, hourly arrival volume, and bed utilization.
- `python/generate_dataset.py` — Generates `12,000` anonymized patient visits and `9,000` appointments across `8` facilities and `10` zones.
- `python/analyze_healthcare.py` — Computes mean, median, and **90th-percentile waiting times**, Haversine distance to nearest hospital, facility density per 10k residents, and `PressureScore = 0.35D + 0.35W + 0.20C + 0.10N`.
- `powerbi/dax_measures.dax` & `powerbi/dashboard_spec.md` — Power BI 5-page specification and DAX formulas.
- `dashboard/index.html` — Interactive 5-page operations & accessibility dashboard driven by `outputs/dashboard_data.js`.

## Observed Findings (`outputs/summary_metrics.json`)
- **Waiting-Time Skew**: Overall average wait is `44.9 min`, median is `37.0 min`, and **90th percentile reaches `83.0 min`** (**Dermatology** `p90 = 117.0 min`, **Orthopedics** `p90 = 104.0 min`).
- **Peak Hours & No-Shows**: Patient arrivals peak between **9:00–11:00 AM** (`1,702` visits at `10:00 AM`); overall no-show rate is `11.48%` (`20.72%` in Dermatology).
- **Service Pressure**: **General Medicine** leads the operational `PressureScore` (`78.9`) driven by high volume (`3,352` visits).
- **Spatial Access Gaps**: **3 out of 10** zones (**Southwest Fringe** `11.55 km`, **Outer Ring South** `8.89 km`, **Northeast Ward** `6.76 km`) have `0` facilities within 5 km.

## How to Run
```bash
python python/generate_dataset.py
python python/analyze_healthcare.py
```
Open `dashboard/index.html` in any browser to inspect all 5 dashboard pages.

> **Disclaimer:** Operational and geographic accessibility analysis only; makes no medical or clinical conclusions.


## Publish with GitHub Pages

This project is prepared to publish from the repository root:
- Keep `index.html` in the top-level repository folder.
- Keep the `outputs/` folder beside it; the homepage loads `outputs/dashboard_data.js`.
- In GitHub, open **Settings → Pages**.
- Choose **Deploy from a branch**, branch **main**, folder **/(root)**, then click **Save**.
- In **Actions**, wait for **pages build and deployment** to finish successfully.

Your expected URL format is:
`https://YOUR-GITHUB-USERNAME.github.io/REPOSITORY-NAME/`

The original `dashboard/index.html` is retained.
