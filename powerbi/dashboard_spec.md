# Power BI 5-Page Dashboard Architecture — Healthcare Accessibility

1. **Page 1 — Healthcare Overview**: Total visits, Average & 90th-percentile waiting times, No-show rate, Facilities analysed.
2. **Page 2 — Patient Flow**: Hourly patient arrival curve, Peak periods, Hospital workload (`visits_per_bed`).
3. **Page 3 — Waiting-Time Intelligence**: Avg, Median, and 90th percentile waiting times by department + Service Pressure Score (`0.35D + 0.35W + 0.20C + 0.10N`).
4. **Page 4 — Appointment Performance**: Department no-show and cancellation rates.
5. **Page 5 — Healthcare Accessibility Map**: Geographic zone scatter/bubble map, distance to nearest hospital (`km`), facilities within 5 km, underserved zones.
