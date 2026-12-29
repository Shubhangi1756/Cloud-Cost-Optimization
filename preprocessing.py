
import pandas as pd

DATASET_PATH = "dataset/cloud_data.csv"


def load_data():
    """Load and clean cloud billing dataset."""

    df = pd.read_csv(DATASET_PATH)

    # Convert date columns
    df["Usage Start Date"] = pd.to_datetime(
        df["Usage Start Date"], errors="coerce"
    )

    df["Usage End Date"] = pd.to_datetime(
        df["Usage End Date"], errors="coerce"
    )

    # Remove duplicate records
    df = df.drop_duplicates()

    # Handle missing numerical values
    numeric_columns = [
        "Usage Quantity",
        "CPU Utilization (%)",
        "Memory Utilization (%)",
        "Network Inbound Data (Bytes)",
        "Network Outbound Data (Bytes)",
        "Total Cost (INR)"
    ]

    for col in numeric_columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")
        df[col] = df[col].fillna(df[col].median())

    # Remove records without essential information
    df = df.dropna(
        subset=["Resource ID", "Service Name", "Usage Start Date"]
    )

    return df


def prepare_daily_cost(df):
    """Aggregate cloud cost by date."""

    daily_cost = (
        df.groupby("Usage Start Date")["Total Cost (INR)"]
        .sum()
        .reset_index()
        .sort_values("Usage Start Date")
    )

    daily_cost["Day"] = (
        daily_cost["Usage Start Date"]
        - daily_cost["Usage Start Date"].min()
    ).dt.days

    daily_cost["Month"] = (
        daily_cost["Usage Start Date"].dt.month
    )

    daily_cost["Year"] = (
        daily_cost["Usage Start Date"].dt.year
    )

    return daily_cost
