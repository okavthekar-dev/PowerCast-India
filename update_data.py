# POWERcast INDIA - AUTOMATED DATA UPDATE PIPELINE

from pathlib import Path
import requests
import os
import pandas as pd
import numpy as np
import joblib
import shutil
import hashlib
import tempfile
import argparse
import sys
import traceback
import msvcrt

from contextlib import (
    contextmanager,
    redirect_stdout,
    redirect_stderr
)

from datetime import datetime

# CONFIGURATION

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"

BACKUP_DIR = BASE_DIR / "backups"

LOG_DIR = BASE_DIR / "logs"

DEPLOYMENT_PATH = BASE_DIR / "deployment_data.csv"

DOWNLOAD_PATH = DATA_DIR / "study3_states_latest.csv"

REGISTRY_PATH = (
    BASE_DIR
    / "production_horizon_models"
    / "production_model_registry.pkl"
)

DATA_URL = (
    "https://raw.githubusercontent.com/"
    "Deducinnamoroll/Grid-Sentinel/main/"
    "Dataset/study3_states.csv"
)

MAX_FORECAST_HORIZON = 37

DOWNLOAD_TIMEOUT = 120


# INITIALIZATION

def initialize():

    DATA_DIR.mkdir(exist_ok=True)
    BACKUP_DIR.mkdir(exist_ok=True)
    LOG_DIR.mkdir(exist_ok=True)

    if not DEPLOYMENT_PATH.is_file():
        raise FileNotFoundError(
            "Deployment dataset not found."
        )

    if not REGISTRY_PATH.is_file():
        raise FileNotFoundError(
            "Production model registry not found."
        )

    print("Initialization successful.")
    print("Project directory:", BASE_DIR)
    print("Deployment dataset:", DEPLOYMENT_PATH.exists())
    print("Production registry:", REGISTRY_PATH.exists())
    print("Backup directory:", BACKUP_DIR.exists())
    print("Log directory:", LOG_DIR.exists())


# AUTOMATED DATA DOWNLOAD

def download_latest_data():

    temp_path = DOWNLOAD_PATH.with_suffix(".tmp")

    print("\nDownloading latest dataset...")

    try:

        with requests.get(
            DATA_URL,
            timeout=DOWNLOAD_TIMEOUT,
            stream=True
        ) as response:

            response.raise_for_status()

            with open(temp_path, "wb") as file:

                for chunk in response.iter_content(
                    chunk_size=8192
                ):

                    if chunk:
                        file.write(chunk)

        # Basic download validation
        if temp_path.stat().st_size == 0:
            raise ValueError("Downloaded dataset is empty.")

        # Replace downloaded snapshot
        os.replace(temp_path, DOWNLOAD_PATH)

        print("Dataset downloaded successfully.")
        print("Saved to:", DOWNLOAD_PATH)
        print("File size:", DOWNLOAD_PATH.stat().st_size, "bytes")

        return DOWNLOAD_PATH

    except Exception:

        if temp_path.exists():
            temp_path.unlink()

        raise


# SCHEMA AND DATA QUALITY VALIDATION

def validate_downloaded_data():

    print("\nValidating downloaded dataset...")

    # Load downloaded dataset
    df = pd.read_csv(DOWNLOAD_PATH)

    if df.empty:
        raise ValueError("Downloaded dataset contains no records.")

    # Read existing deployment schema
    required_columns = pd.read_csv(
        DEPLOYMENT_PATH,
        nrows=0
    ).columns.tolist()

    # Check required columns
    missing_columns = set(required_columns) - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {sorted(missing_columns)}"
        )

    extra_columns = set(df.columns) - set(required_columns)

    print("Downloaded dataset shape:", df.shape)
    print("Missing columns:", sorted(missing_columns))
    print("Extra columns:", sorted(extra_columns))

    # Validate dates
    df["date"] = pd.to_datetime(
        df["date"],
        format="%Y-%m-%d",
        errors="raise"
    )

    if df["date"].isna().any():
        raise ValueError("Missing dates detected.")

    # Load production model registry
    registry = joblib.load(REGISTRY_PATH)

    production_states = set(registry.keys())

    available_states = set(df["state"].dropna().unique())

    missing_states = production_states - available_states

    if missing_states:
        raise ValueError(
            f"Missing production states: {sorted(missing_states)}"
        )

    # Retain only supported states and columns
    df = df.loc[
        df["state"].isin(production_states),
        required_columns
    ].copy()

    # Check duplicate state-date records
    duplicate_count = df.duplicated(
        subset=["state", "date"]
    ).sum()

    if duplicate_count > 0:
        raise ValueError(
            f"Duplicate state-date records: {duplicate_count}"
        )

    # Validate required numerical columns
    numerical_columns = [
        "max_demand_met_mw",
        "energy_met_mu",
        "drawal_schedule_mu",
        "od_ud_mu"
    ]

    for col in numerical_columns:

        df[col] = pd.to_numeric(
            df[col],
            errors="raise"
        )

        if np.isinf(df[col].to_numpy(dtype=float)).any():
            raise ValueError(
                f"Infinite values detected in {col}"
            )

    # Sort validated dataset
    df = df.sort_values(
        ["state", "date"]
    ).reset_index(drop=True)

    print("\nDataset validation successful.")
    print("Validated shape:", df.shape)
    print("Production states:", df["state"].nunique())
    print("Earliest date:", df["date"].min().date())
    print("Latest date:", df["date"].max().date())
    print("Duplicate records:", duplicate_count)

    print("\nMissing values in forecasting columns:")
    print(df[numerical_columns].isna().sum())

    return df

# NEW OBSERVATION DETECTION

def detect_new_observations(validated_df):

    print("\nChecking for new observations...")

    # Load existing deployment data
    deployment_df = pd.read_csv(
        DEPLOYMENT_PATH,
        parse_dates=["date"]
    )

    current_cutoff = deployment_df["date"].max()

    source_cutoff = validated_df["date"].max()

    print("Current deployment date:", current_cutoff.date())
    print("Latest source date:", source_cutoff.date())

    production_states = set(
        deployment_df["state"].unique()
    )

    # Verify that current production states share a cutoff
    state_cutoffs = (
        deployment_df
        .dropna(subset=["max_demand_met_mw"])
        .groupby("state")["date"]
        .max()
    )

    if (
        set(state_cutoffs.index) != production_states
        or not state_cutoffs.eq(current_cutoff).all()
    ):
        raise ValueError(
            "Production states have inconsistent latest actual dates."
        )

    # Reject outdated source data
    if source_cutoff < current_cutoff:

        raise ValueError(
            "Source dataset is older than deployment data."
        )

    # Extract genuinely new observations
    new_rows = validated_df[
        validated_df["date"] > current_cutoff
    ].copy()

    if new_rows.empty:

        print("No new observations available.")
        print("Production dataset update not required.")

        return deployment_df, new_rows

    # Required forecasting columns
    required_features = [
        "max_demand_met_mw",
        "energy_met_mu",
        "drawal_schedule_mu",
        "od_ud_mu"
    ]

    # Reject missing or non-finite values
    if not np.isfinite(
        new_rows[required_features].to_numpy(dtype=float)
    ).all():

        raise ValueError(
            "Invalid forecasting values in new observations."
        )

    # Reject invalid demand values
    if (new_rows["max_demand_met_mw"] <= 0).any():

        raise ValueError(
            "Zero or negative demand detected."
        )

    # Calculate expected new dates
    expected_dates = pd.date_range(
        start=current_cutoff + pd.Timedelta(days=1),
        end=source_cutoff,
        freq="D"
    )

    # Check complete state-date coverage
    expected_records = pd.MultiIndex.from_product(
        [sorted(production_states), expected_dates],
        names=["state", "date"]
    )

    actual_records = pd.MultiIndex.from_frame(
        new_rows[["state", "date"]]
    )

    missing_records = expected_records.difference(
        actual_records
    )

    unexpected_records = actual_records.difference(
        expected_records
    )

    if len(missing_records) > 0:

        raise ValueError(
            f"Missing state-date records: {len(missing_records)}"
        )

    if len(unexpected_records) > 0:

        raise ValueError(
            f"Unexpected state-date records: {len(unexpected_records)}"
        )

    print("\nNew observation validation successful.")

    print("New observations:", len(new_rows))
    print("New calendar days:", len(expected_dates))
    print("States covered:", new_rows["state"].nunique())
    print("Missing state-date records:", len(missing_records))
    print("New period start:", new_rows["date"].min().date())
    print("New period end:", new_rows["date"].max().date())

    return deployment_df, new_rows

# HISTORICAL REVISION DETECTION

def detect_historical_revisions(deployment_df, validated_df):

    print("\nChecking historical data revisions...")

    current_cutoff = deployment_df["date"].max()

    key_columns = ["state", "date"]

    required_columns = [
        "max_demand_met_mw",
        "energy_met_mu",
        "drawal_schedule_mu",
        "od_ud_mu"
    ]

    # Existing production history
    old_history = deployment_df[
        key_columns + required_columns
    ].copy()

    # Downloaded history up to the deployment cutoff
    source_history = validated_df.loc[
        validated_df["date"] <= current_cutoff,
        key_columns + required_columns
    ].copy()

    # Compare historical records
    comparison = old_history.merge(
        source_history,
        on=key_columns,
        how="outer",
        suffixes=("_old", "_new"),
        indicator=True,
        validate="one_to_one"
    )

    removed_records = (
        comparison["_merge"] == "left_only"
    ).sum()

    added_records = (
        comparison["_merge"] == "right_only"
    ).sum()

    print("Existing historical records:", len(old_history))
    print("Source historical records:", len(source_history))
    print("Removed historical records:", removed_records)
    print("Added historical records:", added_records)

    # Compare records present in both datasets
    matched = comparison[
        comparison["_merge"] == "both"
    ].copy()

    revision_flags = pd.DataFrame(
        index=matched.index
    )

    print("\nHistorical value revisions:")

    for col in required_columns:

        old_values = matched[f"{col}_old"]

        new_values = matched[f"{col}_new"]

        changed = ~np.isclose(
            old_values.to_numpy(dtype=float),
            new_values.to_numpy(dtype=float),
            rtol=0,
            atol=1e-9,
            equal_nan=True
        )

        revision_flags[col] = changed

        print(f"{col}: {changed.sum()}")

    revised_records = int(
        revision_flags.any(axis=1).sum()
    )

    print("\nTotal revised historical records:", revised_records)

    # Conservative historical revision policy
    if (
        removed_records > 0
        or added_records > 0
        or revised_records > 0
    ):

        raise ValueError(
            "Historical revisions detected. "
            "Manual review required before deployment."
        )

    print("Historical revision check passed.")

    return True

# PRODUCTION FEATURE COMPATIBILITY

def validate_production_compatibility(
    deployment_df,
    new_rows
):

    import forecast_engine as engine

    from unittest.mock import patch

    print("\nValidating production compatibility...")

    # Create candidate deployment dataset
    candidate_df = pd.concat(
        [
            deployment_df,
            new_rows[deployment_df.columns]
        ],
        ignore_index=True
    ).sort_values(
        ["state", "date"]
    ).reset_index(drop=True)

    # Verify dataset integrity
    if candidate_df.duplicated(
        subset=["state", "date"]
    ).any():

        raise ValueError(
            "Duplicate records in candidate dataset."
        )

    registry = engine.production_registry

    production_states = sorted(registry.keys())

    if set(candidate_df["state"].unique()) != set(production_states):

        raise ValueError(
            "Candidate dataset state configuration mismatch."
        )

    candidate_cutoff = candidate_df["date"].max()

    passed_states = 0

    passed_forecasts = 0

    # Temporarily use the candidate dataset
    with patch.object(engine, "state_df", candidate_df):

        for state in production_states:

            artifact = registry[state]

            # Prepare state-specific data
            (
                state_raw,
                demand_original,
                demand_imputed
            ) = engine.prepare_state_data(state)

            latest_date = demand_original.dropna().index.max()

            if latest_date != candidate_cutoff:

                raise ValueError(
                    f"Inconsistent latest actual date: {state}"
                )

            # Validate holiday calendar year
            holiday_dates = pd.DatetimeIndex(
                pd.to_datetime(artifact["holiday_dates"])
            ).dropna()

            if (
                holiday_dates.empty
                or latest_date.year not in holiday_dates.year
            ):

                raise ValueError(
                    f"Holiday calendar requires updating: {state}"
                )

            # Generate production features
            features = engine.create_features(
                state_raw,
                demand_imputed,
                artifact
            )

            required_features = list(
                artifact["features"]
            )

            X_latest = features.loc[
                [latest_date],
                required_features
            ]

            # Validate feature count
            if X_latest.shape[1] != len(required_features):

                raise ValueError(
                    f"Feature count mismatch: {state}"
                )

            # Validate feature values
            if not np.isfinite(
                X_latest.to_numpy(dtype=float)
            ).all():

                raise ValueError(
                    f"Invalid production features: {state}"
                )

            # Test representative forecasting horizons
            for horizon in [
                1,
                7,
                MAX_FORECAST_HORIZON
            ]:

                target_date = (
                    latest_date
                    + pd.Timedelta(days=horizon)
                )

                result = engine.forecast_state_demand(
                    state,
                    target_date
                )

                if (
                    result["status"] != "forecast"
                    or result["horizon_days"] != horizon
                    or not np.isfinite(result["value_mw"])
                    or result["value_mw"] <= 0
                    or result["method"] !=
                    artifact["horizon_methods"][horizon]
                ):

                    raise ValueError(
                        f"Invalid forecast: {state}, "
                        f"horizon {horizon}"
                    )

                passed_forecasts += 1

            passed_states += 1

            print(f"Passed: {state}")

    print("\nProduction compatibility validation successful.")

    print("Candidate dataset shape:", candidate_df.shape)
    print("Latest actual date:", candidate_cutoff.date())
    print("States passed:", passed_states)
    print("Forecast tests passed:", passed_forecasts)

    return candidate_df

# AUTOMATIC BACKUP AND SAFE DEPLOYMENT

def deploy_updated_data(deployment_df, candidate_df):

    print("\nPreparing production dataset update...")

    # Prevent unnecessary replacement
    if len(candidate_df) <= len(deployment_df):

        raise ValueError(
            "Candidate dataset contains no additional records."
        )

    # Verify current deployment has not changed
    current_df = pd.read_csv(
        DEPLOYMENT_PATH,
        parse_dates=["date"]
    )

    pd.testing.assert_frame_equal(
        current_df,
        deployment_df,
        check_dtype=False,
        check_exact=False,
        rtol=1e-12,
        atol=1e-12
    )

    # Generate timestamped backup filename
    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    BACKUP_DIR.mkdir(exist_ok=True)

    backup_path = (
        BACKUP_DIR /
        f"deployment_data_{timestamp}.csv"
    )

    # Create backup
    shutil.copy2(
        DEPLOYMENT_PATH,
        backup_path
    )

    # Verify backup integrity
    original_hash = hashlib.sha256(
        DEPLOYMENT_PATH.read_bytes()
    ).hexdigest()

    backup_hash = hashlib.sha256(
        backup_path.read_bytes()
    ).hexdigest()

    if original_hash != backup_hash:

        raise ValueError(
            "Backup integrity verification failed."
        )

    print("Backup created:", backup_path)
    print("Backup integrity verified: True")

    # Create a unique temporary file
    with tempfile.NamedTemporaryFile(
        dir=DEPLOYMENT_PATH.parent,
        suffix=".csv",
        prefix="deployment_temp_",
        delete=False
    ) as temp_file:

        temp_path = Path(temp_file.name)

    try:

        # Write candidate dataset
        candidate_df.to_csv(
            temp_path,
            index=False
        )

        # Reload temporary dataset
        verified_df = pd.read_csv(
            temp_path,
            parse_dates=["date"]
        )

        # Verify saved contents
        pd.testing.assert_frame_equal(
            candidate_df.reset_index(drop=True),
            verified_df,
            check_dtype=False,
            check_exact=False,
            rtol=1e-12,
            atol=1e-12
        )

        print("Temporary dataset verification passed.")

        # Ensure production file remains unchanged
        current_hash = hashlib.sha256(
            DEPLOYMENT_PATH.read_bytes()
        ).hexdigest()

        if current_hash != original_hash:

            raise ValueError(
                "Deployment dataset changed during update."
            )

        # Safely replace production dataset
        os.replace(
            temp_path,
            DEPLOYMENT_PATH
        )

        print("\nDeployment dataset updated successfully.")

        print("Previous records:", len(deployment_df))
        print("Updated records:", len(verified_df))

        print(
            "New records added:",
            len(verified_df) - len(deployment_df)
        )

        print(
            "Latest actual date:",
            verified_df["date"].max().date()
        )

        print("Backup available:", backup_path.exists())

        return backup_path

    finally:

        if temp_path.exists():

            temp_path.unlink()

# ============================================================
# PROCESS LOCKING
# ============================================================

@contextmanager
def acquire_update_lock():

    lock_path = BASE_DIR / "update_data.lock"

    with open(lock_path, "a+b") as lock_file:

        lock_file.seek(0)

        try:

            msvcrt.locking(
                lock_file.fileno(),
                msvcrt.LK_NBLCK,
                1
            )

        except OSError as error:

            raise RuntimeError(
                "Unable to acquire update lock. "
                "Another update may already be running."
            ) from error

        try:

            print("Update lock acquired.")

            yield

        finally:

            lock_file.seek(0)

            msvcrt.locking(
                lock_file.fileno(),
                msvcrt.LK_UNLCK,
                1
            )

            print("Update lock released.")

# CONSOLE AND FILE LOGGING

class Tee:

    def __init__(self, *streams):

        self.streams = streams

    def write(self, message):

        for stream in self.streams:

            stream.write(message)
            stream.flush()

        return len(message)

    def flush(self):

        for stream in self.streams:

            stream.flush()

# SAFE PIPELINE EXECUTION

def run_update(apply_update=False):

    LOG_DIR.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    log_path = LOG_DIR / (
        f"data_update_{timestamp}_{os.getpid()}.log"
    )

    with open(
        log_path,
        "w",
        encoding="utf-8"
    ) as log_file:

        with redirect_stdout(
            Tee(sys.stdout, log_file)
        ), redirect_stderr(
            Tee(sys.stderr, log_file)
        ):

            print("=" * 60)

            print("Update started:", datetime.now())
            print("Log file:", log_path)

            try:

                with acquire_update_lock():

                    main(apply_update=apply_update)

                print("\nUpdate status: SUCCESS")

                return 0

            except Exception:

                print("\nUpdate status: FAILED")

                traceback.print_exc()

                return 1

            finally:

                print("Update finished:", datetime.now())

                print("=" * 60)


# MAIN PIPELINE

def main(apply_update=False):

    print("\nPowerCast India - Automated Data Update")

    print(
        "Execution mode:",
        "APPLY" if apply_update else "DRY RUN"
    )

    initialize()

    download_latest_data()

    validated_df = validate_downloaded_data()

    deployment_df, new_rows = detect_new_observations(
        validated_df
    )

    detect_historical_revisions(
        deployment_df,
        validated_df
    )

    # Stop if no new observations are available
    if new_rows.empty:

        print("\nProduction dataset is already up to date.")
        print("No deployment changes required.")

        return

    # Validate candidate dataset
    candidate_df = validate_production_compatibility(
        deployment_df,
        new_rows
    )

    # Deploy only when explicitly requested
    if apply_update:

        backup_path = deploy_updated_data(
            deployment_df,
            candidate_df
        )

        print("\nProduction update completed.")
        print("Recovery backup:", backup_path)

    else:

        print("\nDry run completed successfully.")
        print("New observations available:", len(new_rows))
        print("Candidate records:", len(candidate_df))
        print("Production dataset unchanged.")


# SCRIPT ENTRY POINT

if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="PowerCast India automated data updater"
    )

    parser.add_argument(
        "--apply",
        action="store_true",
        help="Apply validated updates to production data"
    )

    args = parser.parse_args()

    raise SystemExit(
    run_update(apply_update=args.apply)
)