
from pathlib import Path
import joblib
import pandas as pd
import threading


BASE_DIR = Path(__file__).resolve().parent

DATA_PATH = BASE_DIR / "deployment_data.csv"

REGISTRY_PATH = (
    BASE_DIR
    / "production_horizon_models"
    / "production_model_registry.pkl"
)


state_df = pd.read_csv(
    DATA_PATH,
    parse_dates=["date"]
)

state_df["date"] = (
    pd.to_datetime(state_df["date"])
    .dt.normalize()
)

production_registry = joblib.load(
    REGISTRY_PATH
)

# AUTOMATIC DATA REFRESH CONFIGURATION

data_refresh_lock = threading.RLock()

loaded_data_version = None


OPERATIONAL_COLUMNS = [
    "energy_met_mu",
    "drawal_schedule_mu",
    "od_ud_mu"
]

# AUTOMATIC DATA REFRESH

def get_data_version():

    file_stats = DATA_PATH.stat()

    return (
        file_stats.st_mtime_ns,
        file_stats.st_size,
        file_stats.st_ino
    )


def refresh_data_if_changed():

    global state_df
    global loaded_data_version

    with data_refresh_lock:

        current_version = get_data_version()

        # Reuse existing data if unchanged
        if current_version == loaded_data_version:

            return False

        # Load candidate dataset
        refreshed_df = pd.read_csv(
            DATA_PATH,
            parse_dates=["date"]
        )

        refreshed_df["date"] = pd.to_datetime(
            refreshed_df["date"],
            errors="raise"
        ).dt.normalize()

        # Validate dataset
        if refreshed_df.empty:

            raise ValueError(
                "Refreshed deployment dataset is empty."
            )

        if refreshed_df["date"].isna().any():

            raise ValueError(
                "Missing dates in refreshed dataset."
            )

        if refreshed_df.duplicated(
            subset=["state", "date"]
        ).any():

            raise ValueError(
                "Duplicate records in refreshed dataset."
            )

        if set(refreshed_df["state"].unique()) != set(
            production_registry.keys()
        ):

            raise ValueError(
                "Refreshed dataset state mismatch."
            )

        # Check whether file changed during reading
        if get_data_version() != current_version:

            raise RuntimeError(
                "Dataset changed during refresh."
            )

        # Replace in-memory dataset
        state_df = refreshed_df

        loaded_data_version = current_version

        print("\nProduction dataset refreshed.")
        print("Records:", len(state_df))
        print("Latest date:", state_df["date"].max().date())

        return True


def get_available_states():
    return sorted(production_registry.keys())

def prepare_state_data(state_name):

    data_snapshot = state_df

    state_raw = data_snapshot[
    data_snapshot["state"] == state_name
    ].copy()

    if state_raw.empty:
        raise ValueError(
            f"No data found for state: {state_name}"
        )

    state_raw = state_raw.sort_values("date")

    demand_original = (
        state_raw
        .set_index("date")[
            "max_demand_met_mw"
        ]
        .sort_index()
    )

    full_index = pd.date_range(
        demand_original.index.min(),
        demand_original.index.max(),
        freq="D"
    )

    demand_original = (
        demand_original.reindex(full_index)
    )

    demand_imputed = demand_original.interpolate(
        method="linear",
        limit=3,
        limit_direction="both"
    )

    return (
        state_raw,
        demand_original,
        demand_imputed
    )


def create_features(
    state_raw,
    demand_imputed,
    artifact
):

    index = demand_imputed.index

    features = pd.DataFrame(index=index)

    for lag in [
        1, 2, 3, 7,
        14, 21, 28, 30
    ]:
        features[
            f"demand_lag_{lag}"
        ] = demand_imputed.shift(lag)

    features["rolling_mean_7"] = (
        demand_imputed.shift(1).rolling(7).mean()
    )

    features["rolling_mean_14"] = (
        demand_imputed.shift(1).rolling(14).mean()
    )

    features["rolling_mean_30"] = (
        demand_imputed.shift(1).rolling(30).mean()
    )

    features["rolling_std_7"] = (
        demand_imputed.shift(1).rolling(7).std()
    )

    features["rolling_std_14"] = (
        demand_imputed.shift(1).rolling(14).std()
    )

    features["rolling_std_30"] = (
        demand_imputed.shift(1).rolling(30).std()
    )

    features["day_of_week"] = index.dayofweek
    features["month"] = index.month
    features["day_of_year"] = index.dayofyear

    features["week_of_year"] = (
        index.isocalendar()
        .week
        .astype(int)
        .to_numpy()
    )

    features["is_weekend"] = (
        index.dayofweek >= 5
    ).astype(int)

    holiday_dates = pd.DatetimeIndex(
        pd.to_datetime(
            artifact["holiday_dates"]
        )
    ).normalize()

    features["is_holiday"] = (
        index.isin(holiday_dates)
    ).astype(int)

    if len(artifact["features"]) > 20:

        operational = (
            state_raw
            .set_index("date")[
                OPERATIONAL_COLUMNS
            ]
            .sort_index()
            .reindex(index)
        )

        for col in OPERATIONAL_COLUMNS:

            for lag in [
                1, 7, 14, 30
            ]:

                features[
                    f"{col}_lag_{lag}"
                ] = operational[
                    col
                ].shift(lag)

    return features


def forecast_state_demand(
    state_name,
    target_date
):

    target_date = pd.Timestamp(
        target_date
    ).normalize()

    if state_name not in production_registry:
        raise ValueError(
            f"No production model found for {state_name}"
        )

    artifact = production_registry[
        state_name
    ]

    (
        state_raw,
        demand_original,
        demand_imputed
    ) = prepare_state_data(
        state_name
    )

    actual_demand = (
        demand_original.dropna()
    )

    latest_actual_date = (
        actual_demand.index.max()
    )

    # Historical date

    if target_date <= latest_actual_date:

        if target_date not in demand_original.index:
            raise ValueError(
                f"No demand record for "
                f"{target_date.date()}"
            )

        value = demand_original.loc[
            target_date
        ]

        if pd.isna(value):
            raise ValueError(
                f"Demand unavailable for "
                f"{target_date.date()}"
            )

        return {
            "state": state_name,
            "target_date": target_date.date().isoformat(),
            "status": "actual",
            "value_mw": float(value),
            "horizon_days": 0,
            "method": "Actual",
            "model_features": len(
                artifact["features"]
            ),
            "latest_actual_date": (
                latest_actual_date
                .date()
                .isoformat()
            ),
            "model_trained_through": (
                pd.Timestamp(
                    artifact["trained_through"]
                )
                .date()
                .isoformat()
            )
        }

    # --------------------------------------------------------
    # Future date
    # --------------------------------------------------------

    horizon = (
        target_date - latest_actual_date
    ).days

    if horizon > 37:
        raise ValueError(
            f"Forecast horizon is {horizon} days. "
            "Supported range is 1–37 days."
        )

    method = artifact[
        "horizon_methods"
    ][horizon]

    latest_value = float(
        actual_demand.loc[
            latest_actual_date
        ]
    )

    # --------------------------------------------------------
    # Naive
    # --------------------------------------------------------

    if method == "Naive":

        prediction = latest_value

    else:

        features = create_features(
            state_raw,
            demand_imputed,
            artifact
        )

        state_features = artifact[
            "features"
        ]

        X_origin = features.loc[
            [latest_actual_date],
            state_features
        ]

        if X_origin.isna().any().any():

            missing = (
                X_origin.columns[
                    X_origin.isna().iloc[0]
                ].tolist()
            )

            raise ValueError(
                "Missing forecast features: "
                + ", ".join(missing)
            )

        model = artifact[
            "horizon_models"
        ][horizon]

        prediction = float(
            model.predict(
                X_origin
            )[0]
        )

    return {
        "state": state_name,
        "target_date": target_date.date().isoformat(),
        "status": "forecast",
        "value_mw": prediction,
        "horizon_days": horizon,
        "method": method,
        "model_features": len(
            artifact["features"]
        ),
        "latest_actual_date": (
            latest_actual_date
            .date()
            .isoformat()
        ),
        "latest_actual_value_mw": latest_value,
        "model_trained_through": (
            pd.Timestamp(
                artifact["trained_through"]
            )
            .date()
            .isoformat()
        )
    }


def get_history(
    state_name,
    days=30
):

    state_raw = state_df[
        state_df["state"] == state_name
    ].copy()

    if state_raw.empty:
        raise ValueError(
            f"No data found for state: {state_name}"
        )

    history = (
        state_raw
        .sort_values("date")
        .dropna(
            subset=["max_demand_met_mw"]
        )
        [["date", "max_demand_met_mw"]]
        .tail(days)
    )

    return [
        {
            "date": row["date"]
                .date()
                .isoformat(),
            "demand_mw": float(
                row["max_demand_met_mw"]
            )
        }
        for _, row in history.iterrows()
    ]
# ============================================================
# FORECAST METADATA
# ============================================================

def get_forecast_metadata(state_name):

    if state_name not in production_registry:
        raise ValueError(
            f"No production model found for {state_name}"
        )

    _, demand_original, _ = prepare_state_data(
        state_name
    )

    actual_demand = demand_original.dropna()

    if actual_demand.empty:
        raise ValueError(
            f"No actual demand available for {state_name}"
        )

    earliest_actual_date = actual_demand.index.min()

    latest_actual_date = actual_demand.index.max()

    max_horizon = 37

    max_forecast_date = (
        latest_actual_date
        + pd.Timedelta(days=max_horizon)
    )

    return {
        "state": state_name,
        "earliest_actual_date": earliest_actual_date.date().isoformat(),
        "latest_actual_date": latest_actual_date.date().isoformat(),
        "max_forecast_horizon": max_horizon,
        "max_forecast_date": max_forecast_date.date().isoformat()
    }
