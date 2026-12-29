
import pandas as pd


def analyze_resources(df):

    results = df.copy()

    # Calculate average resource utilization
    results["Average Utilization (%)"] = (
        results["CPU Utilization (%)"] +
        results["Memory Utilization (%)"]
    ) / 2

    # Identify potentially underutilized resources
    results["Optimization Status"] = "Normal"

    low_usage = (
        (results["CPU Utilization (%)"] < 20) &
        (results["Memory Utilization (%)"] < 20)
    )

    results.loc[
        low_usage, "Optimization Status"
    ] = "Potentially Underutilized"

    # Identify high utilization resources
    high_usage = (
        (results["CPU Utilization (%)"] > 85) |
        (results["Memory Utilization (%)"] > 85)
    )

    results.loc[
        high_usage, "Optimization Status"
    ] = "High Utilization"

    return results


def generate_recommendations(df):

    analyzed = analyze_resources(df)

    recommendations = analyzed[
        analyzed["Optimization Status"] != "Normal"
    ].copy()

    recommendations["Recommendation"] = (
        recommendations["Optimization Status"].map({
            "Potentially Underutilized":
                "Review resource sizing and consider rightsizing.",
            "High Utilization":
                "Review capacity and consider scaling."
        })
    )

    return recommendations[
        [
            "Resource ID",
            "Service Name",
            "CPU Utilization (%)",
            "Memory Utilization (%)",
            "Total Cost (INR)",
            "Optimization Status",
            "Recommendation"
        ]
    ]


def calculate_resource_summary(df):

    recommendations = generate_recommendations(df)

    return {
        "total_resources": df["Resource ID"].nunique(),
        "underutilized": (
            recommendations["Optimization Status"]
            == "Potentially Underutilized"
        ).sum(),
        "high_utilization": (
            recommendations["Optimization Status"]
            == "High Utilization"
        ).sum()
    }
