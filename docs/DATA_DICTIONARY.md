# Data dictionary

IDs: NK 南崗; CH 全興; PN 屏南; KH 南科高雄; HS 新竹. TIE represents tied first place.

Inputs:
- regional_power.csv: regional peak supply/demand (provisional MW); surplus = supply minus demand.
- substations.csv: capacity MVA, peak load MW, published utilization percent.
- water_inputs.csv: capacity_2025 m³/day, annual_supply m³/year; daily supply = annual/365; utilization = daily/capacity × 100.
- park_points.csv: WGS84 coordinates in decimal degrees, regional assignment and provenance.
- water_year_check.csv: annual supply reconciliation (m³/year).
- network_metrics.csv: nearest facility distance (km), counts within inclusive radii 10,20,30,50 km; research-derived aggregate metrics.

Outputs:
- normalized_matrix.csv: five Min-Max indicators in [0,1].
- baseline_scores.csv: dimension and overall scores in [0,100], ranks.
- power_weight_sensitivity.csv: 101 weights × 5 parks.
- network_radius_sensitivity.csv: 4 radii × 5 parks, alpha=0.5.
- mcda_sensitivity.csv: radius_km, alpha (distance weight), w_E/w_W/w_N (dimension weights), E/W/N (unit scores), overall score [0,100]; 23,100 rows.
- rank_sensitivity.csv: ordered scenario parameters and semicolon-separated winning IDs; 4,620 rows.
- winner_summary.csv: sole first counts and tied scenarios.

UTF-8 CSV; scores are relative to the five-candidate set, not absolute feasibility.

## Local GIS reconstruction
- facility_audit.csv (authorized local input): id, name, latitude and longitude (WGS84 decimal degrees), include (True/False); original archive includes 23 audit rows, 14 included.
- distances.csv (local only): park_id, facility_id, distance_km; all 70 candidate-facility pairs.
- network_metrics.csv (generated locally): same schema as public processed network metrics.
- network_metrics_details.csv (local only): metrics plus nearest facility name and ID.

See [GIS reproduction guide](GIS_REPRODUCTION.md).
