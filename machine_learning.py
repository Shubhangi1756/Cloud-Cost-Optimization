
import pandas as pd
import numpy as np

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score

from preprocessing import prepare_daily_cost


def predict_cloud_cost(df):

    daily_cost = prepare_daily_cost(df)

    if len(daily_cost) < 10:
        raise ValueError(
            "At least 10 daily observations are required."
        )

    features = ["Day", "Month", "Year"]

    X = daily_cost[features]
    y = daily_cost["Total Cost (INR)"]

    # Chronological train-test split
    split = int(len(daily_cost) * 0.8)

    X_train = X.iloc[:split]
    X_test = X.iloc[split:]

    y_train = y.iloc[:split]
    y_test = y.iloc[split:]

    # Train model
    model = RandomForestRegressor(
        n_estimators=100,
        random_state=42,
        min_samples_leaf=2
    )

    model.fit(X_train, y_train)

    # Evaluate model
    test_predictions = model.predict(X_test)

    mae = mean_absolute_error(
        y_test, test_predictions
    )

    r2 = (
        r2_score(y_test, test_predictions)
        if len(y_test) > 1 else None
    )

    # Generate future dates
    last_date = daily_cost["Usage Start Date"].max()

    future_dates = pd.date_range(
        start=last_date + pd.Timedelta(days=1),
        periods=30,
        freq="D"
    )

    future_data = pd.DataFrame({
        "Usage Start Date": future_dates
    })

    future_data["Day"] = (
        future_dates - daily_cost["Usage Start Date"].min()
    ).days

    future_data["Month"] = future_dates.month
    future_data["Year"] = future_dates.year

    # Predict future expenditure
    future_predictions = model.predict(
        future_data[features]
    )

    future_predictions = np.maximum(
        future_predictions, 0
    )

    forecast = pd.DataFrame({
        "Date": future_dates,
        "Predicted Cost (INR)": future_predictions
    })

    return {
        "model": model,
        "mae": mae,
        "r2": r2,
        "forecast": forecast,
        "predicted_total": future_predictions.sum(),
        "actual": y_test,
        "predictions": test_predictions
    }
