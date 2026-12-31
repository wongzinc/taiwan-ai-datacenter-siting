# Validation

Recovered original V101 archive was executed again in a local environment: PASS for five baseline score rows, all 4,620 scenario winners, 23,100 generated scenario score rows and 70 WGS84 distances generated. Original archive documentation also reports comparison against v52 base scenario: maximum absolute score difference 1.57e-12 and distance difference 1.05e-12 km.

Public adaptation validates baseline against docs/reference_baseline.csv, tolerance 1e-8, and the SHA-256 of ordered winner IDs joined by LF with final LF (from original reference_winners.csv):
c64ca9fc4518be8e3b5419a2d4e8c0a5c049630e07f4026fdfcc735b29014e35

Scenario order: radius 10,20,30,50; alpha 0,.25,.5,.75,1; electricity weight i/20 for i=0..20; water j/20 for j=0..20-i; network remainder. Tie tolerance 1e-8 points; park order NK,CH,PN,KH,HS. Optional local GIS audit compares distances/counts to public aggregates. Full upstream data extraction and exact report figure layout are not covered by public scoring validation.

## GitHub Actions verification

Run 47550908440 completed successfully: checkout, Python setup, public scoring validation, and CSV artifact upload all passed. https://github.com/wongzinc/taiwan-ai-datacenter-siting/actions/runs/47550908440

Full scenario CSVs are also committed in results/. They were regenerated from the same numerical inputs using equivalent arithmetic; floating-point text formatting may differ from the original Python archive. The Python workflow remains the canonical reproducibility procedure.

## GIS-to-MCDA end-to-end validation (2026-12-31)

The new `scripts/reproduce_gis.py` was executed locally against the original private V101 audit (23 candidates, 14 included) and published park-point inputs. The computed network metrics were then passed directly to `scripts/run_all.py --network-metrics` and compared against the original archive.

| Check | Result |
| --- | --- |
| Original park–facility distance pairs | 70/70; max absolute difference 6.96e-13 km |
| Nearest facility identity and name | 5/5 |
| Counts across 10, 20, 30, 50 km | 20/20, exact |
| Baseline scores and ranks | 5/5, tolerance 1e-8 |
| Ordered scenario winners | 4,620/4,620, exact SHA-256 match |
| Scenario rows and all score values | 23,100/23,100, maximum absolute difference 1.25e-12 |
| Synthetic GIS tests | 3/3 passed |

Local environment: Python 3 with pyproj 3.7.1 installed; the repository retains the original pyproj 3.7.2 pin for installation. Floating-point differences are below the validation threshold. Procedure: [GIS reproduction guide](GIS_REPRODUCTION.md). Public CI exercises only synthetic GIS fixtures and the public aggregate-scoring workflow. The private source audit, individual distances and original archive are not included.
