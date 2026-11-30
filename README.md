# ⚡ PowerCast India — Electricity Demand Forecasting

![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python&logoColor=white)
![Machine Learning](https://img.shields.io/badge/Machine%20Learning-Scikit--learn-orange)
![Flask](https://img.shields.io/badge/Backend-Flask-black?logo=flask)
![Time Series](https://img.shields.io/badge/Forecasting-Time%20Series-purple)
![Render](https://img.shields.io/badge/Cloud-Render-46E3B7?logo=render)
![Status](https://img.shields.io/badge/Status-Cloud%20Deployed-brightgreen)
![Data License](https://img.shields.io/badge/Data%20License-CC%20BY--SA%204.0-blue)

## 🌐 Live Dashboard

[![Launch Dashboard](https://img.shields.io/badge/Launch-PowerCast%20India-2563EB?style=for-the-badge&logo=render&logoColor=white)](https://powercast-india.onrender.com)

**Live Application:** https://powercast-india.onrender.com

Explore historical electricity demand and generate forecasts across 32 Indian states and union territory groups directly from your browser.

> The application is hosted on Render's free tier. Initial loading may take longer after inactivity. The cloud application currently uses a deployed dataset snapshot.

---

## 📌 Project Overview

PowerCast India is an end-to-end machine learning system designed to forecast daily peak electricity demand met across Indian states and union territory groups.

The project combines electrical power systems, time series analysis, machine learning, data engineering, MLOps, backend development and cloud deployment into a unified forecasting platform.

Unlike conventional machine learning notebooks, PowerCast India integrates trained forecasting models into an interactive, publicly accessible web application, supported by an automated local data update pipeline.

## 🎯 Project Objectives

- Forecast daily peak electricity demand met.
- Analyze historical electricity consumption patterns.
- Develop state-specific forecasting models.
- Select suitable models for different forecast horizons.
- Evaluate forecasting performance against a persistence baseline.
- Automate data ingestion and validation.
- Deploy machine learning models through a REST API.
- Provide an interactive cloud-hosted forecasting dashboard.

## 🚀 Key Features

- Electricity demand forecasting across 32 states and UT groups.
- Direct multi-step forecasting from 1 to 37 days.
- 1,184 state-horizon configurations.
- State-specific and horizon-specific model selection.
- Interactive historical demand visualization.
- Lag, rolling-window and calendar feature engineering.
- Automated local daily dataset downloads.
- Historical revision detection.
- Production model compatibility validation.
- Automatic dataset backups and safe replacement.
- Process locking and failure logging.
- Automatic backend dataset refresh without restarting Flask.
- Windows Task Scheduler integration.
- REST API-based forecasting.
- Public cloud deployment using Render and Gunicorn.

## 📊 Project Statistics

| Parameter | Value |
|---|---:|
| Supported states/UT groups | 32 |
| Production dataset records | 90,047 |
| Original training-period dataset records | 87,199 |
| Maximum forecast horizon | 37 days |
| State-horizon configurations | 1,184 |
| Production feature configurations | 20 or 32 features |
| Historical data start date | 31 December 2018 |
| Production model training cutoff | 25 August 2026 |
| Deployed dataset cutoff | 22 November 2026 |
| Recent-data evaluation period | 89 additional calendar days |
| Recent-data forecast evaluations | 84,064 |
| Local automated update schedule | Daily at 9:00 AM IST |
| Cloud hosting | Render |

Dataset statistics represent the November 2026 deployment snapshot and may change through subsequent updates.

---

## ⚡ Problem Statement

Accurate electricity demand forecasting plays an important role in power generation scheduling, load management, resource allocation and electricity grid planning.

Electricity demand exhibits complex temporal behaviour influenced by seasonal patterns, weekly variations, holidays and changing consumption characteristics.

PowerCast India addresses this problem by developing a machine learning forecasting system that uses historical electricity demand and available operational parameters to estimate future maximum demand met in megawatts (MW).

## 📂 Dataset

The project uses the **India Power Grid — NLDC Daily PSP Reports** dataset published by Halcyon Vector.

| Attribute | Description |
|---|---|
| Original source | NLDC / Grid-India |
| Dataset publisher | Halcyon Vector |
| Platform | Kaggle |
| Primary dataset | study3_states.csv |
| Frequency | Daily |
| Forecasting target | max_demand_met_mw |
| Target unit | Megawatts (MW) |
| Dataset license | CC BY-SA 4.0 |

### Important Variables

| Variable | Description |
|---|---|
| date | Observation date |
| state | State or UT group |
| max_demand_met_mw | Maximum electricity demand met |
| energy_met_mu | Energy met in million units |
| drawal_schedule_mu | Scheduled energy drawal |
| od_ud_mu | Overdrawal or underdrawal |

**Dataset source:** https://www.kaggle.com/datasets/halcyonvector/india-power-grid-nldc-daily-psp-reports

**Data source repository:** https://github.com/Deducinnamoroll/Grid-Sentinel

See [Dataset Documentation](data/README.md) for licensing, attribution and preprocessing information.

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[NLDC / Grid-India Reports] --> B[Structured Dataset]
    B --> C[Exploratory Data Analysis]
    C --> D[Data Preprocessing]
    D --> E[Feature Engineering]
    E --> F[Model Training]
    F --> G[Time Series Validation]
    G --> H[Horizon-Specific Model Selection]
    H --> I[Production Model Registry]

    B --> J[Local Automated Data Pipeline]
    J --> K[Validation and Revision Detection]
    K --> L[Backup and Safe Deployment]
    L --> M[Local Production Dataset]

    I --> N[Forecasting Engine]
    M --> N
    N --> O[Local Flask API]
    O --> P[Local Dashboard]

    Q[Windows Task Scheduler] --> J

    I --> R[GitHub Repository]
    S[Published Dataset Snapshot] --> R
    R --> T[Render Cloud Deployment]
    T --> U[Gunicorn and Flask]
    U --> V[Public Dashboard]
```

The local and cloud applications currently maintain separate dataset copies. Automatic synchronization of updated data to the cloud is a planned enhancement.

## 🧠 Machine Learning Methodology

### 1. Exploratory Data Analysis

The electricity demand dataset was analyzed to identify:

- Long-term demand trends.
- Weekly and monthly consumption patterns.
- Seasonal variations.
- Missing observations.
- State-specific demand characteristics.
- Autocorrelation and partial autocorrelation.
- Statistical stationarity.

### Statistical Techniques

- Augmented Dickey-Fuller test (ADF).
- KPSS stationarity test.
- Autocorrelation Function (ACF).
- Partial Autocorrelation Function (PACF).
- STL seasonal decomposition.
- Descriptive statistical analysis.

### 2. Data Preprocessing

- Date conversion and chronological sorting.
- Filtering supported states and UT groups.
- Duplicate detection.
- Missing-value analysis.
- Daily time series reconstruction.
- Limited interpolation of historical demand gaps.
- Numerical and schema validation.

### 3. Feature Engineering

#### Demand Lag Features

Historical demand observations from:

- 1 day
- 2 days
- 3 days
- 7 days
- 14 days
- 21 days
- 28 days
- 30 days

#### Rolling Statistical Features

- 7-day rolling mean and standard deviation.
- 14-day rolling mean and standard deviation.
- 30-day rolling mean and standard deviation.

Rolling statistics use shifted historical observations.

#### Calendar Features

- Day of week.
- Month.
- Day of year.
- Week of year.
- Weekend indicator.
- Indian holiday indicator.

#### Operational Features

Historical lagged values of:

- Energy met.
- Scheduled drawal.
- Overdrawal and underdrawal.

Production models use either 20 or 32 features depending on the selected state-specific configuration.

### 4. Models Evaluated

| Model | Role |
|---|---|
| Naive Persistence | Forecasting baseline |
| Linear Regression | Linear forecasting model |
| Ridge Regression | Regularized linear model |
| Random Forest Regressor | Nonlinear ensemble model |
| Gradient Boosting Regressor | Sequential ensemble model |

### 5. Time Series Validation

The model development process incorporates:

- Chronological train-validation-test separation.
- Time series cross-validation.
- Hyperparameter tuning.
- Horizon-specific model evaluation.
- Naive baseline comparison.
- Out-of-sample backtesting.
- Rolling-origin forecast evaluation.

Chronological validation is used to reduce temporal data leakage.

### 6. Direct Multi-Step Forecasting

PowerCast India uses a direct multi-step forecasting approach.

Instead of recursively feeding predicted values into subsequent forecasts, the system selects a corresponding forecasting method for each target horizon.

For example:

| Target horizon | Forecasting method |
|---|---|
| Day 1 | Selected day-1 method |
| Day 7 | Selected day-7 method |
| Day 14 | Selected day-14 method |
| Day 37 | Selected day-37 method |

The selected method may be Linear Regression, Ridge Regression or the Naive baseline, depending on state-specific and horizon-specific evaluation results.

The production registry supports 1,184 state-horizon configurations.

---

## 📈 Model Performance

The deployed production models were evaluated using an additional 89 calendar days of observations beyond the original model training cutoff.

### Recent-Data Evaluation

- 32 supported states and UT groups.
- 37 forecasting horizons.
- 84,064 forecast evaluations.
- Rolling-origin backtesting.
- Comparison against naive persistence forecasting.
- No model retraining during the evaluation.

### Aggregate Results

| Metric | Naive Baseline | Production Models |
|---|---:|---:|
| MAE (MW) | 891.82 | **744.91** |
| RMSE (MW) | 1,732.59 | **1,402.72** |
| MAPE | 11.46% | **9.25%** |
| WAPE | 11.58% | **9.68%** |

### Key Achievement

**16.47% reduction in aggregate MAE compared with the naive persistence baseline.**

### State-Horizon Performance

| Performance relative to baseline | Configurations |
|---|---:|
| Better | 991 |
| Equal | 93 |
| Worse | 100 |
| Total | 1,184 |

The production forecasting system demonstrated overall improvement over the persistence baseline. However, performance varies across individual states and forecast horizons.

These results describe historical backtesting performance and do not guarantee future forecasting accuracy.

### Evaluation Files

- [Final Horizon Test Results](all_state_horizon_final_test_results.csv)
- [Horizon Selection Strategy](all_state_horizon_selection_strategy.csv)
- [Direct Horizon Validation](all_state_direct_horizon_validation.csv)
- [State-Level Results](state_final_results.csv)

The recent-data evaluation methodology is documented in `data_extraction.ipynb`.

---

## 🔄 Automated Data Update Pipeline

PowerCast India includes an automated local data ingestion and deployment pipeline implemented in `update_data.py`.

### Pipeline Workflow

```mermaid
flowchart TD
    A[Windows Task Scheduler] --> B[Acquire Process Lock]
    B --> C[Download Latest Dataset]
    C --> D[Validate Schema and Data Quality]
    D --> E[Detect New Observations]
    E --> F[Check Historical Revisions]
    F --> G{New Data Available?}
    G -- No --> H[Preserve Existing Dataset]
    G -- Yes --> I[Validate Production Compatibility]
    I --> J[Generate Representative Forecasts]
    J --> K[Create Verified Backup]
    K --> L[Validate Temporary Dataset]
    L --> M[Atomic Dataset Replacement]
    M --> N[Automatic Backend Refresh]
    H --> O[Record Execution Status]
    N --> O
    O --> P[Release Process Lock]
```

### Data Validation

The updater verifies:

- Required dataset columns.
- Supported production states.
- Valid dates.
- Duplicate state-date records.
- Missing or non-finite forecasting values in new observations.
- Positive electricity demand values.
- Complete daily state coverage for new observations.
- Historical data consistency.
- Production feature compatibility.
- Valid representative forecast outputs.

Historical revisions affecting forecasting variables require manual review before deployment.

### Reliability and Safety

The automated pipeline incorporates:

- Timestamped recovery backups.
- SHA-256 backup integrity verification.
- Temporary-file-based deployment.
- Atomic dataset replacement.
- Windows-native process locking.
- Failure logging.
- Explicit execution exit codes.
- Temporary file cleanup.
- Fault injection testing.
- Request-driven dataset refresh.

If no new observations are available, the existing production dataset remains unchanged.

## ⏰ Automatic Local Daily Updates

Windows Task Scheduler is configured to run the local data updater automatically.

| Configuration | Value |
|---|---|
| Task name | PowerCast India Daily Update |
| Frequency | Daily |
| Scheduled time | 9:00 AM IST |
| Execution mode | APPLY |
| Failure retry interval | 30 minutes |
| Maximum retries | 3 |
| Concurrent execution | Do not start another instance |
| Logging | Enabled |
| Automatic model retraining | Not enabled |

The local scheduler requires an available computer, internet connectivity and a logged-in Windows user session.

---

## ☁️ Cloud Deployment

PowerCast India is deployed on Render using a Flask application served through Gunicorn.

### Cloud Architecture

```mermaid
flowchart LR
    A[GitHub Repository] --> B[Render Web Service]
    B --> C[Gunicorn]
    C --> D[Flask API]
    D --> E[Forecasting Engine]
    F[Production Models] --> E
    G[Dataset Snapshot] --> E
    E --> D
    D --> H[Public Dashboard]
    H --> I[End User]
```

### Deployment Configuration

| Parameter | Configuration |
|---|---|
| Hosting platform | Render |
| Runtime | Python 3.12.13 |
| Web framework | Flask |
| Production server | Gunicorn |
| Source control | GitHub |
| Gunicorn workers | 1 |
| Threads | 2 |
| Health endpoint | /api/health |

### Build Command

```bash
pip install -r requirements.txt
```

### Start Command

```bash
gunicorn --bind 0.0.0.0:$PORT --workers 1 --threads 2 --timeout 120 app:app
```

### Cloud Verification

| Test | Result |
|---|---|
| Cloud deployment | Passed |
| API health | Passed |
| Production metadata | Passed |
| Forecast generation | Passed |
| Local-cloud forecast consistency | Passed |

The cloud application operates independently of the local Flask server.

Automatic cloud dataset synchronization has not yet been implemented. The current cloud deployment serves the dataset snapshot stored in the GitHub repository.

---

## 🖥️ Interactive Dashboard

The PowerCast India dashboard enables users to:

- Select an Indian state or UT group.
- View historical electricity demand.
- Select a target forecasting date.
- Generate electricity demand forecasts.
- Identify the selected forecasting method.
- Review forecast horizons.
- Inspect the latest available actual demand.
- Understand the available historical and forecasting date boundaries.

**[Open PowerCast India Dashboard](https://powercast-india.onrender.com)**

### Example Forecast

| Parameter | Value |
|---|---|
| State | Maharashtra |
| Forecast target date | 1 December 2026 |
| Latest actual date | 22 November 2026 |
| Latest actual demand | 27,269 MW |
| Forecast horizon | 9 days |
| Selected model | Linear Regression |
| Model features | 20 |
| Predicted electricity demand | **27,846.26 MW** |

The example was verified through both local and cloud REST API requests using the November 2026 dataset snapshot.

---

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Data processing | Pandas, NumPy |
| Machine learning | Scikit-learn |
| Statistical analysis | Statsmodels, SciPy |
| Visualization | Matplotlib, Seaborn |
| Feature engineering | Holidays, Pandas, NumPy |
| Model serialization | Joblib |
| Backend | Flask |
| Frontend | HTML, CSS, JavaScript |
| Production server | Gunicorn |
| Data ingestion | Requests |
| Development | Jupyter Notebook |
| Local automation | Windows Task Scheduler |
| Version control | GitHub |
| Cloud hosting | Render |

## 📁 Repository Structure

```text
PowerCast-India/
│
├── data/
│   ├── README.md
│   ├── study3_states.csv
│   ├── study3_states_latest.csv
│   └── data_dictionary.xlsx
│
├── production_horizon_models/
│   ├── production_model_registry.pkl
│   └── State-specific horizon models
│
├── static/
│   ├── app.js
│   ├── style.css
│   ├── favicon.png
│   └── favicon.svg
│
├── templates/
│   └── index.html
│
├── app.py
├── forecast_engine.py
├── update_data.py
├── deployment_data.csv
│
├── Electricity_Demand_Forecasting.ipynb
├── data_extraction.ipynb
├── Deployment.ipynb
│
├── all_state_direct_horizon_validation.csv
├── all_state_horizon_final_test_results.csv
├── all_state_horizon_selection_strategy.csv
├── state_final_results.csv
├── state_model_registry.csv
│
├── requirements.txt
├── requirements-dev.txt
├── .python-version
├── .gitignore
└── README.md
```

Runtime logs, local backups, temporary files and earlier experimental model artifacts are excluded from version control.

## 📓 Project Notebooks

| Notebook | Description |
|---|---|
| Electricity_Demand_Forecasting.ipynb | EDA, feature engineering, model training and evaluation |
| data_extraction.ipynb | Data extraction, update validation and recent-data backtesting |
| Deployment.ipynb | Flask application development and deployment testing |

Some experimental artifacts are generated during notebook execution rather than distributed with the repository. Full notebook reproducibility in a fresh environment remains to be verified.

---

## ⚙️ Local Installation

### Prerequisites

- Python 3.12.13.
- Git or a downloaded repository copy.
- Windows for the automated data updater.
- Internet connection for dataset updates.

### 1. Download the Repository

Clone or download the repository using GitHub's Code menu.

Open a terminal in the project directory.

### 2. Create a Virtual Environment

```powershell
python -m venv .venv
```

### 3. Install Production Dependencies

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

For model training, statistical analysis and notebook development:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
```

CairoSVG may require additional system-level dependencies.

### 4. Start the Local Application

```powershell
.\.venv\Scripts\python.exe -m flask --app app run --host 127.0.0.1 --port 5000 --no-reload --with-threads
```

### 5. Open the Dashboard

```text
http://127.0.0.1:5000/
```

The local Flask development server is intended for local testing. The cloud deployment uses Gunicorn.

Only load trusted serialized model artifacts.

---

## 🔌 REST API

| Method | Endpoint | Description |
|---|---|---|
| GET | /api/health | Application health |
| GET | /api/states | Supported states |
| GET | /api/history | Historical electricity demand |
| GET | /api/metadata | Available date boundaries |
| POST | /api/forecast | Generate electricity demand forecast |

### Health Check

```text
https://powercast-india.onrender.com/api/health
```

### Historical Demand

```text
https://powercast-india.onrender.com/api/history?state=Maharashtra&days=30
```

### Production Metadata

```text
https://powercast-india.onrender.com/api/metadata?state=Maharashtra
```

### Example Forecast Request

```json
{
  "state": "Maharashtra",
  "target_date": "2026-12-01"
}
```

### Example API Response

```json
{
  "state": "Maharashtra",
  "status": "forecast",
  "target_date": "2026-12-01",
  "value_mw": 27846.263173683088,
  "horizon_days": 9,
  "method": "Linear",
  "model_features": 20,
  "latest_actual_date": "2026-11-22",
  "latest_actual_value_mw": 27269.0,
  "model_trained_through": "2026-08-25"
}
```

### PowerShell API Example

```powershell
$body = @{
    state = "Maharashtra"
    target_date = "2026-12-01"
} | ConvertTo-Json

Invoke-RestMethod `
-Uri "https://powercast-india.onrender.com/api/forecast" `
-Method Post `
-ContentType "application/json" `
-Body $body
```

Forecast dates and results depend on the currently deployed dataset.

---

## 🔄 Updating the Local Dataset

### Dry Run

Download and validate new data without modifying the production dataset.

```powershell
.\.venv\Scripts\python.exe update_data.py
```

### Apply Mode

Download, validate, back up and deploy new observations.

```powershell
.\.venv\Scripts\python.exe update_data.py --apply
```

The updater currently uses Windows-specific process locking through `msvcrt`.

### Windows Task Scheduler Configuration

- Program: Absolute path to the project's Python executable.
- Arguments: `update_data.py --apply`
- Start in: Absolute path to the project directory.
- Trigger: Daily at 9:00 AM.
- Failure retries: Every 30 minutes, up to three times.
- Concurrent execution: Do not start a new instance.

---

## ✅ Testing and Verification

PowerCast India has undergone:

| Test | Status |
|---|---|
| Dataset schema validation | Passed |
| Historical revision detection | Passed |
| Outdated source rejection | Passed |
| New observation detection | Passed |
| Production state compatibility | 32/32 passed |
| Representative forecast compatibility | 96/96 passed |
| Backup integrity verification | Passed |
| Simulated deployment failure | Passed |
| Temporary file cleanup | Passed |
| Concurrent updater protection | Passed |
| Failure logging | Passed |
| Process lock recovery | Passed |
| Automatic dataset replacement simulation | Passed |
| Local Flask API testing | Passed |
| Manual Task Scheduler execution | Passed |
| Cloud application health | Passed |
| Cloud forecast generation | Passed |
| Local-cloud prediction consistency | Passed |

Automatic deployment of genuinely new observations and unattended scheduled execution still require ongoing operational verification.

## ⚠️ Current Limitations

- Forecast accuracy depends on historical data quality and availability.
- Maximum forecasting horizon is limited to 37 days beyond the latest actual observation.
- The forecasting target represents maximum electricity demand met, rather than unrestricted demand.
- Automatic model retraining is not implemented.
- Continuous model drift monitoring is not implemented.
- Prediction intervals are not currently provided.
- Holiday calendars require periodic maintenance.
- Automatic dataset updates are currently local and Windows-specific.
- Cloud dataset synchronization is not yet automated.
- Free cloud hosting may introduce cold-start delays.
- Full reproducibility in a fresh training environment remains to be verified.
- Concurrent live requests during dataset replacement have not been stress-tested.

## 🔮 Future Enhancements

- GitHub Actions-based automatic cloud data updates.
- Automated model retraining.
- Concept drift and data drift monitoring.
- Forecast uncertainty and prediction intervals.
- Weather-based forecasting features.
- Temperature and humidity integration.
- Advanced model evaluation.
- Cross-platform update automation.
- Centralized data storage.
- Advanced production monitoring and alerting.

## 💡 Skills Demonstrated

### Electrical Engineering

- Electricity demand analysis.
- Power system operational data interpretation.
- State-level electricity consumption analysis.
- Load forecasting fundamentals.

### Machine Learning and Data Science

- Regression modeling.
- Time series forecasting.
- Feature engineering.
- Statistical analysis.
- Hyperparameter tuning.
- Model evaluation.
- Multi-horizon forecasting.
- Baseline performance comparison.

### Data Engineering and MLOps

- Automated data ingestion.
- Data validation.
- Production model registries.
- Safe dataset deployment.
- Process locking.
- Failure recovery.
- Logging and operational testing.

### Software Engineering and Deployment

- Flask REST API development.
- Interactive dashboard development.
- GitHub version control.
- Dependency management.
- Gunicorn configuration.
- Render cloud deployment.
- Automated task scheduling.

---

## 📜 Dataset License and Attribution

The source dataset is licensed under **Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)**, as stated in the original dataset documentation.

Redistributed datasets and adapted dataset files retain the applicable CC BY-SA 4.0 license.

**Dataset:** India Power Grid — NLDC Daily PSP Reports

**Publisher:** Halcyon Vector

**Original source:** NLDC / Grid-India

**License:** https://creativecommons.org/licenses/by-sa/4.0/

See [Dataset Documentation](data/README.md) for additional attribution.

The dataset license is separate from the licensing of the original project source code. No separate source-code license is specified at present.

## 🙏 Acknowledgements

- NLDC / Grid-India for publishing electricity grid reports.
- Halcyon Vector for collecting and publishing the structured dataset.
- The Python and open-source machine learning communities.
- GitHub for version control.
- Render for cloud application hosting.

## Disclaimer

PowerCast India is an independent educational and machine learning research project. It is not affiliated with NLDC or Grid-India.

Forecasts are intended for educational and analytical purposes and should not be used as the sole basis for operational electricity grid decisions.

---

**PowerCast India — Connecting Electrical Engineering, Machine Learning and Cloud Technology.**

[![Open Live Dashboard](https://img.shields.io/badge/Open-Live%20Dashboard-2563EB?style=for-the-badge)](https://powercast-india.onrender.com)
