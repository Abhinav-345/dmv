# Synthetic data dictionary

All rows are fictional. The two generators each initialize a NumPy random generator with **12413036**. The traffic generator uses a second reproducible stream from the roll number and topic number for pedestrian casualty counts. All raw sources are bundled. Reconciled tables in `outputs/` retain missing measurements. Fitted imputers supply model inputs within the training pipeline.

## Topic 43 · Pedestrian safety

The CSV has one observation per intersection and calendar month, plus eight deliberately repeated rows. The nested JSON has one object per site. Six sites per plan in each of three zones yields 72 sites, each observed for 24 months. The January 2025 rollout gives the study a full year on each side.

| Field | Meaning |
| --- | --- |
| `site_id`, `month` | Composite observation key. Canonical site IDs run from J001 to J072. Months use YYYY-MM. |
| `reported_zone` | Zone recorded in the monthly source, including a small number of conflicts. |
| `crossings` | Estimated pedestrian crossings per site-month. A person may cross more than once. This is the exposure denominator for rates. |
| `speed_kmh`, `speed_copy` | Mean vehicle speed in km/h and redundant secondary reading with a small scale offset. The redundant field is excluded from the model. |
| `heavy_share` | Fraction of traffic consisting of heavy vehicles, between 0 and 1. |
| `uptime`, `review_days` | Fraction of scheduled system time online and enforcement review delay in days. Blank for comparison sites and before rollout. |
| `crashes` | Total crashes involving a pedestrian, including crashes of all severities. |
| `serious`, `fatal` | Mutually exclusive crash counts classified by worst pedestrian injury. |
| `deaths`, `serious_injuries` | People killed and people seriously injured. A single crash may injure multiple people or involve both a death and a serious injury. |
| `asset.id`, `asset.zone` | Canonical site key and zone in the JSON register. |
| `plan.arm`, `plan.start` | Comparison, red-light camera, speed camera or alcohol detection plan. Start month is blank for comparison sites. |
| `zone`, `arm`, `start`, `period`, `quarter` | Reconciled dimensions used to compare plans and aggregate time periods. |
| `crash_rate`, `speed_arm` | Crashes per 100,000 crossings and a derived flag used to illustrate categorical redundancy. |

Space and case variants of IDs are standardized. The register supplies the canonical zone. Speed values outside the simulation's 5–100 km/h plausibility range are marked missing. Monthly counts are generated from exposure, site risk, seasonal variation, a common year effect and an adjustment for intervention type and operating reliability. In rate tables, counts and exposure are summed before division. The primary comparative estimate averages annual changes across sites with equal site weights.

## Topic 45 · Occupational well-being

The staff survey contains one record per person plus five deliberately repeated rows. The roster contains one record per unit. Each of 36 units contributes 20 staff. Shift varies by unit. The survey records one cross-section of the simulated workforce.

| Field | Meaning |
| --- | --- |
| `person_id`, `unit_id`, `reported_zone` | Unique survey respondent, roster join key and zone as reported in the source survey. |
| `hours`, `minutes_copy` | Weekly duty hours and a redundant copy in minutes. The model excludes the copy. |
| `sleep` | Average nightly sleep, in hours. |
| `balance`, `stress` | Simulated work-life balance and stress scores on 0–100 scales. Higher stress indicates more strain. Higher balance is favourable. |
| `physical`, `quality`, `performance` | Self-rated physical well-being, quality of life and perceived work performance, from 0 to 100. Higher values are favourable. |
| `coping`, `support_used` | Primary coping strategy and indicator of support use (1 for yes, 0 for no). |
| `unit.key`, `unit.zone` | Roster's canonical unit identifier and zone. |
| `welfare.access`, `welfare.rota` | Unit-level service availability (limited, standard or extended) and shift (day, rotating or night). |
| `zone`, `access`, `shift`, `staff_count` | Reconciled dimensions and a constant one per person for weighted cube calculations. |

The survey deliberately contains missing hours, sleep and balance measurements, inconsistent ID formatting and zone conflicts. Week lengths above 168 hours are set to missing. Descriptive means use available responses. In the generator, rota influences hours and sleep, service availability influences uptake, and workload, sleep, balance, support use and unit-level variation contribute to stress. These design choices limit generalization to actual personnel.
