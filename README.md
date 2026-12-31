# AI Data Center Siting in Taiwan

**A GIS-based multi-criteria assessment of electricity, water resources, and network infrastructure**

AI 資料中心該設在哪裡？——基於 GIS、多準則決策與敏感度分析之臺灣園區選址研究

[![Reproduce MCDA](https://github.com/wongzinc/taiwan-ai-datacenter-siting/actions/workflows/reproduce.yml/badge.svg)](https://github.com/wongzinc/taiwan-ai-datacenter-siting/actions/workflows/reproduce.yml)

## Spatial evidence atlas

[Open the interactive GIS atlas](https://wongzinc.github.io/taiwan-ai-datacenter-siting/). Explore candidate locations, geographic search radii, aggregate network metrics, and paired infrastructure comparisons. The public map does not redistribute facility-level source data; the complete private HTML can be loaded locally in the browser without uploading it.

## Research background

The growing demand for AI computing raises an important infrastructure planning question: where should new data centers be located? In Taiwan, a region's electricity supply-demand balance, local grid conditions, water resources, and access to network infrastructure may differ substantially. Selecting a suitable site therefore requires more than assessing national electricity supply alone.

This study evaluates five candidate industrial and science parks in Taiwan using geographic information systems (GIS) and multi-criteria decision analysis (MCDA). It examines how the choice of evaluation criteria, their relative importance, and the spatial extent of network analysis affect site rankings.

The electricity and water indicators primarily use 2025 statistics. The network analysis incorporates an archived PeeringDB snapshot and supplementary telecommunications infrastructure information. This repository documents the methodology, numerical inputs, and reproducible scoring procedures associated with the V101 research report.

## Methodology

The assessment consists of three dimensions and five indicators.

| Dimension | Indicator | Preferred direction |
| --- | --- | --- |
| Electricity | Regional peak electricity supply-demand surplus | Higher |
| Electricity | Main transformer utilization | Lower |
| Water resources | Water supply system utilization | Lower |
| Network infrastructure | Distance to the nearest known interconnection facility | Shorter |
| Network infrastructure | Number of known interconnection facilities within a specified radius | Higher |

The analysis follows four steps:

1. Compile comparable indicators for the five candidate parks, including geographic distance and facility counts.
2. Apply min-max normalization to convert indicators with different units and preferred directions to a common scale from 0 to 1.
3. Use simple additive weighting (SAW) to calculate dimension-level and overall suitability scores on a 0–100 scale. Indicators that are constant across candidates provide no discriminatory information and are excluded from the relevant weighted calculation.
4. Conduct sensitivity analysis by varying dimension weights, network indicator weights, and spatial search radii.

The baseline assigns equal weights to the three dimensions and equal weights to the indicators within each dimension. The baseline network search radius is 20 km.

## Results

### Baseline assessment

| Candidate park | Overall score | Rank |
| --- | ---: | ---: |
| Quanxing Industrial Park (全興) | 86.80 | 1 |
| Nangang Industrial Park (南崗) | 72.54 | 2 |
| Hsinchu Science Park (新竹) | 41.67 | 3 |
| Pingnan Industrial Park (屏南) | 30.77 | 4 |
| Southern Taiwan Science Park, Kaohsiung site (南科高雄) | 26.77 | 5 |

Under the baseline assumptions, Quanxing achieves the highest overall score, followed by Nangang. These scores represent relative performance among the five selected candidates rather than absolute measures of site suitability.

### Sensitivity analysis

The combined sensitivity analysis evaluates 231 combinations of dimension weights at 5-percentage-point intervals, four network search radii (10, 20, 30, and 50 km), and five network distance weights (0%, 25%, 50%, 75%, and 100%). This produces 4,620 scenarios and 23,100 individual site scores.

| Candidate park | Scenarios ranked first without a tie |
| --- | ---: |
| Nangang | 2,289 |
| Quanxing | 1,946 |
| Hsinchu | 379 |
| Pingnan | 0 |
| Kaohsiung | 0 |
| Tied first place | 6 |

Although Quanxing leads the baseline assessment, Nangang ranks first in more of the tested scenarios. This illustrates that the preferred location depends on the relative importance assigned to electricity, water resources, and network infrastructure. The scenario frequencies describe the tested parameter grid; they are not probabilities of a site being optimal.

**Result files:** [Baseline scores](results/baseline_scores.csv) · [All scenario scores](results/mcda_sensitivity.csv) · [Scenario winners](results/rank_sensitivity.csv) · [Winner summary](results/winner_summary.csv)

## Reproducing the analysis

The public scoring workflow requires Python 3.10 or later and uses only the Python standard library.

```bash
git clone https://github.com/wongzinc/taiwan-ai-datacenter-siting.git
cd taiwan-ai-datacenter-siting
python scripts/run_all.py
```

The script regenerates normalized indicators, dimension-level and overall scores, and sensitivity analysis outputs in the `results/` directory. It checks the calculated baseline scores against reference values and verifies the ordered sequence of winners across all 4,620 scenarios using a SHA-256 digest.

The [automated GitHub Actions workflow](https://github.com/wongzinc/taiwan-ai-datacenter-siting/actions) runs the same validation and publishes the generated CSV files as workflow artifacts.

### GIS reproduction (local authorized input)

The standalone GIS program regenerates 70 WGS84 geodesic distances (5 parks × 14 audited facilities), selects each park's nearest facility, and counts facilities within 10, 20, 30 and 50 km. It verifies the results against the public reference metrics and can also compare every distance against the archived reference.

Researchers with authorized access to the original audit can run the two-stage pipeline locally:

```bash
python -m pip install -r requirements.txt
python scripts/reproduce_gis.py --facility-audit private_archive/facility_audit.csv
python scripts/run_all.py --network-metrics private_gis_results/network_metrics.csv --output-dir private_gis_results/scoring
```

**[中文逐步操作指南（GIS 重現）](docs/GIS_REPRODUCTION.md)** — input format, data acquisition, optional comparison with all 70 original distances and 23,100 score rows, output files, and licensing precautions.

The original private archive was used to validate the new pipeline locally: all 70 distances, 5 nearest facilities, 20 radius counts, 4,620 scenario winners and 23,100 individual scores agreed with the original reference (within numerical tolerance). GitHub Actions tests the algorithm on synthetic coordinates and reproduces the public scoring workflow; it does not access the private facility audit.

## Repository structure

| Directory | Contents |
| --- | --- |
| [data/processed/](data/processed/) | Candidate-site indicators and aggregate network metrics |
| [data/raw/](data/raw/) | Guidance on obtaining primary data |
| [scripts/](scripts/) | Analysis and validation code |
| [results/](results/) | Baseline scores and sensitivity analysis results |
| [docs/](docs/) | Data provenance, variable definitions, and validation records |
| [figures/](figures/) | Research figure inventory |
| [report/](report/) | Reference report information |

## Data availability and reproducibility scope

This public repository includes the numerical inputs needed to reproduce the MCDA scoring and sensitivity analysis. Facility-level PeeringDB extracts and certain third-party source files are not redistributed here. The original report and maps are also retained separately pending review of publication and redistribution rights.

Consequently, the public workflow reproduces the analysis from processed indicators. With the authorized local audit, the GIS-to-MCDA pipeline additionally recomputes all network distances, counts and scores from the coordinates. Original source acquisition, the manual facility screening process, and park polygon-centroid extraction are not automatically reproduced by the public workflow. Source references and acquisition information are provided in the [data source documentation](docs/DATA_SOURCES.md). Third-party materials remain subject to their respective terms.

## Limitations

- **Electricity:** Regional peak supply-demand surplus does not represent the additional load that the grid can accommodate. Transformer utilization is a screening indicator, not a site-specific connection capacity assessment.
- **Water resources:** Annual average supply-system utilization does not capture seasonal shortages, peak-day demand, pipeline constraints, or contractual water availability.
- **Network infrastructure:** Distance and facility counts indicate geographical proximity to known interconnection facilities. They do not directly measure latency, bandwidth, redundancy, or the availability of dedicated connections. The facility inventory is not exhaustive.
- **Spatial representation:** Two science park representative locations are based on unofficial coordinates. Land availability is not included in the final scoring model.
- **Model interpretation:** Rankings depend on the selected candidates, indicators, normalization method, and weights. They should not be interpreted as definitive investment or engineering feasibility decisions.

## Conclusion

The findings highlight the importance of evaluating data center infrastructure requirements together rather than relying on a single electricity indicator. Quanxing and Nangang emerge as competitive candidates under the assumptions tested, while changes in evaluation priorities can alter their relative rankings.

The framework is intended as a transparent preliminary screening tool that supports further site-specific investigation, not as a substitute for detailed grid connection, water supply, telecommunications, and land-use assessments.

For further details, see the [data dictionary](docs/DATA_DICTIONARY.md), [validation records](docs/VALIDATION.md), and [archive inventory](docs/ARCHIVE.md).
