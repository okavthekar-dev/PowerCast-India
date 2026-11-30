# Dataset Information

## Original Dataset

**Dataset:** India Power Grid — NLDC Daily PSP Reports

**Publisher:** Halcyon Vector

**Original Source:** National Load Despatch Centre (NLDC) / Grid-India

**Kaggle:** https://www.kaggle.com/datasets/halcyonvector/india-power-grid-nldc-daily-psp-reports

**Source Repository:** https://github.com/Deducinnamoroll/Grid-Sentinel

## Dataset Used

PowerCast India primarily uses `study3_states.csv`, which contains daily state-level electricity supply and demand observations.

The forecasting target is `max_demand_met_mw`, representing maximum demand met in megawatts.

## Data Processing

The original dataset has been processed for this project through:

- Filtering 32 supported Indian states and UT groups.
- Date parsing and chronological sorting.
- Duplicate detection.
- Missing-value analysis.
- Feature engineering.
- Historical revision detection.
- Automated incremental data integration.

## Production Dataset Snapshot

- Records: 90,047
- Supported state/UT groups: 32
- Start date: 31 December 2018
- Latest observation: 22 November 2026
- Frequency: Daily

These figures describe the initial published project snapshot and may change through automated updates.

## Dataset License

The original dataset and redistributed adaptations are licensed under Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0).

License: https://creativecommons.org/licenses/by-sa/4.0/

## Citation

Halcyon Vector (2026). India Power Grid — NLDC Daily PSP Reports [Dataset]. Kaggle.

## Acknowledgements

PowerCast India acknowledges Halcyon Vector for collecting and publishing the structured dataset, and NLDC / Grid-India for the original electricity grid reports.

## Disclaimer

PowerCast India is an independent educational and machine learning research project. It is not affiliated with Grid-India or NLDC. Forecasts are intended for educational and analytical purposes, not operational grid management.
