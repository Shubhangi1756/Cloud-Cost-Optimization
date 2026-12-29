
import streamlit as st
import pandas as pd
import plotly.express as px

# Import project modules
from preprocessing import load_data

from machine_learning import predict_cloud_cost

from cost_optimization import (
    analyze_resources,
    generate_recommendations,
    calculate_resource_summary
)

from visualization import (
    service_cost_chart,
    cost_distribution_chart,
    cpu_chart,
    memory_chart,
    forecast_chart,
    utilization_scatter_chart
)


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Cloud Cost Optimization",
    page_icon="☁️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: linear-gradient(135deg, #080d1b, #101a32);
    color: #ffffff;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
}

section[data-testid="stSidebar"] {
    background: #0d1528;
    border-right: 1px solid #263657;
}

section[data-testid="stSidebar"] * {
    color: #e2e8f0;
}

.hero {
    background: linear-gradient(110deg, #173b76, #4c36a5, #176b9b);
    padding: 30px;
    border-radius: 18px;
    margin-bottom: 25px;
    box-shadow: 0 8px 30px rgba(0,0,0,0.25);
}

.hero h1 {
    font-size: 32px;
    font-weight: 800;
    color: white;
    margin: 0;
}

.hero p {
    color: #dbeafe;
    font-size: 14px;
    margin-top: 10px;
}

.kpi-card {
    background: linear-gradient(145deg, #172642, #111c32);
    border: 1px solid #304467;
    border-radius: 16px;
    padding: 22px;
    min-height: 130px;
    box-shadow: 0 5px 20px rgba(0,0,0,0.18);
}

.kpi-title {
    color: #9fb4d5;
    font-size: 13px;
    font-weight: 600;
}

.kpi-value {
    color: #ffffff;
    font-size: 26px;
    font-weight: 800;
    margin-top: 12px;
}

.kpi-icon {
    font-size: 24px;
    margin-bottom: 10px;
}

.section-title {
    color: #ffffff;
    font-size: 21px;
    font-weight: 700;
    margin-top: 25px;
    margin-bottom: 15px;
}

div[data-testid="stDataFrame"] {
    border: 1px solid #304467;
    border-radius: 12px;
}

.stButton button {
    background: linear-gradient(90deg, #2563eb, #7c3aed);
    color: white;
    border: none;
    border-radius: 9px;
    font-weight: 600;
}

div[data-testid="stMetric"] {
    background: #172642;
    padding: 16px;
    border: 1px solid #304467;
    border-radius: 12px;
}

footer {
    visibility: hidden;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# LOAD DATASET
# ==========================================

@st.cache_data
def get_data():
    return load_data()


try:
    df = get_data()

    required_columns = [
        "Resource ID",
        "Service Name",
        "Usage Start Date",
        "Total Cost (INR)",
        "CPU Utilization (%)",
        "Memory Utilization (%)"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        st.error(f"Missing dataset columns: {missing_columns}")
        st.stop()

    if df.empty:
        st.error("Dataset is empty.")
        st.stop()

except Exception as e:
    st.error(f"Unable to load dataset: {e}")
    st.info(
        "Check that dataset/cloud_data.csv exists "
        "and preprocessing.py is configured correctly."
    )
    st.stop()



# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.markdown("""
<h2 style='color:#60a5fa;'>☁️ CLOUD OPTIMIZER</h2>
<p style='color:#94a3b8;font-size:12px;'>
CLOUD ANALYTICS PLATFORM
</p>
<hr>
""", unsafe_allow_html=True)

# Dashboard Navigation
st.sidebar.markdown("### Dashboard Navigation")

page = st.sidebar.radio(
    "Select Module",
    [
        "Overview",
        "Cost Analysis",
        "Resource Utilization",
        "Cost Prediction",
        "Optimization",
        "Resource Details"
    ],
    key="dashboard_navigation"
)


# Filters
st.sidebar.markdown("---")
st.sidebar.markdown("### 🔍 Filters")

# Cloud Service Filter
services = ["All"] + sorted(
    df["Service Name"].dropna().unique().tolist()
)

selected_service = st.sidebar.selectbox(
    "☁️ Cloud Service",
    services
)

# Region Filter
if "Region / Zone" in df.columns:

    regions = ["All"] + sorted(
        df["Region / Zone"].dropna().unique().tolist()
    )

    selected_region = st.sidebar.selectbox(
        "🌍 Region / Zone",
        regions
    )

else:
    selected_region = "All"

# Date Filter
min_date = df["Usage Start Date"].min().date()
max_date = df["Usage Start Date"].max().date()

selected_dates = st.sidebar.date_input(
    "📅 Usage Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# Apply filters
filtered_df = df.copy()

if selected_service != "All":
    filtered_df = filtered_df[
        filtered_df["Service Name"] == selected_service
    ]

if selected_region != "All":
    filtered_df = filtered_df[
        filtered_df["Region / Zone"] == selected_region
    ]

if len(selected_dates) == 2:

    start_date, end_date = selected_dates

    filtered_df = filtered_df[
        filtered_df["Usage Start Date"].dt.date.between(
            start_date,
            end_date
        )
    ]

if filtered_df.empty:
    st.warning("No records found for the selected filters.")
    st.stop()



# ==========================================
# HEADER
# ==========================================

st.markdown("""
<div class="hero">
    <h1>☁️ Cloud Resource Intelligence</h1>
    <p>
        CLOUD RESOURCE UTILIZATION & COST OPTIMIZATION SYSTEM
        <br>
        Monitor cloud spending, analyze resources and discover
        optimization opportunities.
    </p>
</div>
""", unsafe_allow_html=True)


# ==========================================
# KPI CALCULATIONS
# ==========================================

total_cost = filtered_df["Total Cost (INR)"].sum()
avg_cpu = filtered_df["CPU Utilization (%)"].mean()
avg_memory = filtered_df["Memory Utilization (%)"].mean()
total_resources = filtered_df["Resource ID"].nunique()
total_services = filtered_df["Service Name"].nunique()


# ==========================================
# KPI CARD FUNCTION
# ==========================================

def kpi_card(icon, title, value):
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-icon">{icon}</div>
        <div class="kpi-title">{title}</div>
        <div class="kpi-value">{value}</div>
    </div>
    """, unsafe_allow_html=True)


# ==========================================
# OVERVIEW PAGE
# ==========================================

if page == "Overview":

    st.markdown(
        '<div class="section-title">📊 Cloud Performance Overview</div>',
        unsafe_allow_html=True
    )

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        kpi_card("💰", "TOTAL CLOUD COST", f"₹{total_cost:,.0f}")

    with c2:
        kpi_card("⚡", "AVERAGE CPU", f"{avg_cpu:.2f}%")

    with c3:
        kpi_card("🧠", "AVERAGE MEMORY", f"{avg_memory:.2f}%")

    with c4:
        kpi_card("☁️", "TOTAL RESOURCES", f"{total_resources:,}")

    st.markdown(
        '<div class="section-title">📈 Cost Analytics</div>',
        unsafe_allow_html=True
    )

    col1, col2 = st.columns(2)

    with col1:
        st.plotly_chart(
            service_cost_chart(filtered_df),
            use_container_width=True,
            key="overview_cost"
        )

    with col2:
        st.plotly_chart(
            cost_distribution_chart(filtered_df),
            use_container_width=True,
            key="overview_distribution"
        )

    st.markdown(
        '<div class="section-title">⚙️ Resource Utilization</div>',
        unsafe_allow_html=True
    )

    col1, col2 = st.columns(2)

    with col1:
        st.plotly_chart(
            cpu_chart(filtered_df),
            use_container_width=True,
            key="overview_cpu"
        )

    with col2:
        st.plotly_chart(
            memory_chart(filtered_df),
            use_container_width=True,
            key="overview_memory"
        )

    st.info(
        f"Monitoring {total_resources} resources "
        f"across {total_services} cloud services."
    )


# ==========================================
# COST ANALYSIS PAGE
# ==========================================

elif page == "Cost Analysis":

    st.markdown(
        '<div class="section-title">💰 Cloud Cost Analysis</div>',
        unsafe_allow_html=True
    )

    st.metric(
        "Total Cloud Expenditure",
        f"₹{total_cost:,.2f}"
    )

    col1, col2 = st.columns(2)

    with col1:
        st.plotly_chart(
            service_cost_chart(filtered_df),
            use_container_width=True,
            key="analysis_cost"
        )

    with col2:
        st.plotly_chart(
            cost_distribution_chart(filtered_df),
            use_container_width=True,
            key="analysis_distribution"
        )

    # Date-wise cost analysis

    date_cost = (
        filtered_df
        .dropna(subset=["Usage Start Date"])
        .groupby("Usage Start Date")["Total Cost (INR)"]
        .sum()
        .reset_index()
        .sort_values("Usage Start Date")
    )

    if not date_cost.empty:

        fig = px.line(
            date_cost,
            x="Usage Start Date",
            y="Total Cost (INR)",
            markers=True,
            title="Cloud Cost Over Time",
            labels={
                "Usage Start Date": "Date",
                "Total Cost (INR)": "Cloud Cost (₹)"
            }
        )

        fig.update_traces(
            line=dict(color="#60a5fa", width=3),
            marker=dict(size=6),
            hovertemplate="Date: %{x}<br>Cost: ₹%{y:,.2f}<extra></extra>"
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="#172642",
            plot_bgcolor="#172642",
            font=dict(color="white"),
            height=450
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            key="date_cost_analysis"
        )

    st.subheader("Service-wise Cost Details")

    service_cost = (
        filtered_df
        .groupby("Service Name")["Total Cost (INR)"]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
    )

    st.dataframe(
        service_cost,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "⬇️ Download Cost Analysis",
        service_cost.to_csv(index=False).encode("utf-8"),
        file_name="cloud_cost_analysis.csv",
        mime="text/csv"
    )


# ==========================================
# RESOURCE UTILIZATION PAGE
# ==========================================

elif page == "Resource Utilization":

    st.markdown(
        '<div class="section-title">⚙️ Resource Utilization Analysis</div>',
        unsafe_allow_html=True
    )

    c1, c2 = st.columns(2)

    with c1:
        st.metric("Average CPU Usage", f"{avg_cpu:.2f}%")

        st.plotly_chart(
            cpu_chart(filtered_df),
            use_container_width=True,
            key="resource_cpu"
        )

    with c2:
        st.metric("Average Memory Usage", f"{avg_memory:.2f}%")

        st.plotly_chart(
            memory_chart(filtered_df),
            use_container_width=True,
            key="resource_memory"
        )

    st.subheader("CPU vs Memory Utilization")

    st.plotly_chart(
        utilization_scatter_chart(filtered_df),
        use_container_width=True,
        key="utilization_scatter"
    )


# ==========================================
# MACHINE LEARNING COST PREDICTION
# ==========================================

elif page == "Cost Prediction":

    st.markdown(
        '<div class="section-title">🤖 Machine Learning Cost Prediction</div>',
        unsafe_allow_html=True
    )

    st.write(
        "Predict the next 30 days of cloud expenditure "
        "using a Random Forest Regression model."
    )

    try:
        with st.spinner("Training Machine Learning Model..."):
            result = predict_cloud_cost(filtered_df)

        c1, c2, c3 = st.columns(3)

        with c1:
            st.metric(
                "Predicted 30-Day Cost",
                f"₹{result['predicted_total']:,.2f}"
            )

        with c2:
            st.metric(
                "Mean Absolute Error",
                f"₹{result['mae']:,.2f}"
            )

        with c3:
            r2 = result["r2"]

            st.metric(
                "R² Score",
                "N/A" if r2 is None else f"{r2:.3f}"
            )

        st.divider()

        st.subheader("📈 Future Cost Forecast")

        st.plotly_chart(
            forecast_chart(result["forecast"]),
            use_container_width=True,
            key="cost_forecast"
        )

        st.subheader("Prediction Details")

        st.dataframe(
            result["forecast"],
            use_container_width=True,
            hide_index=True
        )

        csv = result["forecast"].to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "⬇️ Download Prediction Report",
            csv,
            file_name="cloud_cost_prediction.csv",
            mime="text/csv"
        )

        st.info(
            "This is an experimental forecast based on historical "
            "billing data. Prediction accuracy depends on available "
            "history and model performance."
        )

    except (ValueError, KeyError) as e:
        st.warning(f"Prediction unavailable: {e}")

    except Exception as e:
        st.error(f"Machine Learning Error: {e}")


# ==========================================
# RESOURCE OPTIMIZATION PAGE
# ==========================================

elif page == "Optimization":

    st.markdown(
        '<div class="section-title">💡 Smart Resource Optimization</div>',
        unsafe_allow_html=True
    )

    try:
        summary = calculate_resource_summary(filtered_df)

        c1, c2, c3 = st.columns(3)

        with c1:
            st.metric("Total Resources", summary["total_resources"])

        with c2:
            st.metric("Potentially Underutilized", summary["underutilized"])

        with c3:
            st.metric("High Utilization", summary["high_utilization"])

        st.divider()

        st.subheader("Resource Optimization Analysis")

        analyzed = analyze_resources(filtered_df)

        st.dataframe(
            analyzed,
            use_container_width=True,
            hide_index=True
        )

        st.subheader("💡 Optimization Recommendations")

        recommendations = generate_recommendations(filtered_df)

        if recommendations.empty:
            st.success(
                "No resources currently match the optimization screening rules."
            )

        else:
            st.dataframe(
                recommendations,
                use_container_width=True,
                hide_index=True
            )

            csv = recommendations.to_csv(
                index=False
            ).encode("utf-8")

            st.download_button(
                "⬇️ Download Recommendations",
                csv,
                file_name="optimization_recommendations.csv",
                mime="text/csv"
            )

        st.info(
            "Recommendations are based on CPU and memory thresholds. "
            "Review workload requirements before making actual "
            "infrastructure changes."
        )

    except Exception as e:
        st.error(f"Optimization Error: {e}")


# ==========================================
# RESOURCE DETAILS PAGE
# ==========================================

elif page == "Resource Details":

    st.markdown(
        '<div class="section-title">📋 Cloud Resource Inventory</div>',
        unsafe_allow_html=True
    )

    search = st.text_input("🔍 Search Resource ID")

    display_df = filtered_df.copy()

    if search:
        display_df = display_df[
            display_df["Resource ID"]
            .astype(str)
            .str.contains(
                search,
                case=False,
                na=False
            )
        ]

    st.write(f"Total Records: {len(display_df):,}")

    st.dataframe(
        display_df,
        use_container_width=True,
        height=450
    )

    csv = display_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        "⬇️ Download Resource Data",
        data=csv,
        file_name="cloud_resource_data.csv",
        mime="text/csv"
    )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.markdown(
    "<h3 style='color:#60a5fa; text-align:center;'>"
    "☁️ CLOUD RESOURCE INTELLIGENCE"
    "</h3>",
    unsafe_allow_html=True
)

st.markdown(
    "<p style='text-align:center;'>"
    "Cloud Resource Utilization & Cost Optimization System"
    "</p>",
    unsafe_allow_html=True
)

st.caption(
    "Developed using Python, Streamlit, HTML, CSS, Plotly and Machine Learning"
)

st.caption("Academic Cloud Computing Project | 2026")
