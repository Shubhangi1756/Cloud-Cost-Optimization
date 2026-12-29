
import plotly.express as px
import plotly.graph_objects as go


# Common chart design
def apply_chart_style(fig, height=400):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#172642",
        plot_bgcolor="#172642",
        font=dict(
            family="Inter, sans-serif",
            color="#ffffff",
            size=12
        ),
        title=dict(
            font=dict(size=18, color="#ffffff")
        ),
        height=height,
        margin=dict(l=40, r=30, t=65, b=50),
        legend=dict(
            bgcolor="rgba(0,0,0,0)"
        ),
        hoverlabel=dict(
            bgcolor="#101a32",
            font_color="white"
        )
    )

    fig.update_xaxes(
        showgrid=True,
        gridcolor="#304467",
        zerolinecolor="#304467"
    )

    fig.update_yaxes(
        showgrid=True,
        gridcolor="#304467",
        zerolinecolor="#304467"
    )

    return fig


# ==========================================
# 1. SERVICE COST BAR CHART
# ==========================================

def service_cost_chart(df):

    service_cost = (
        df.groupby("Service Name")["Total Cost (INR)"]
        .sum()
        .nlargest(10)
        .reset_index()
        .sort_values("Total Cost (INR)", ascending=True)
    )

    fig = px.bar(
        service_cost,
        x="Total Cost (INR)",
        y="Service Name",
        orientation="h",
        color="Total Cost (INR)",
        color_continuous_scale="Blues",
        title="Top 10 Cloud Services by Cost",
        labels={
            "Total Cost (INR)": "Total Cost (₹)",
            "Service Name": "Cloud Service"
        }
    )

    fig.update_traces(
        marker_line_width=0,
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Cost: ₹%{x:,.2f}"
            "<extra></extra>"
        )
    )

    return apply_chart_style(fig)


# ==========================================
# 2. CLOUD COST DISTRIBUTION PIE CHART
# ==========================================

def cost_distribution_chart(df):

    service_cost = (
        df.groupby("Service Name")["Total Cost (INR)"]
        .sum()
        .reset_index()
    )

    fig = px.pie(
        service_cost,
        names="Service Name",
        values="Total Cost (INR)",
        hole=0.50,
        title="Cloud Cost Distribution",
        color_discrete_sequence=px.colors.qualitative.Bold
    )

    fig.update_traces(
        textposition="inside",
        textinfo="percent",
        hovertemplate=(
            "<b>%{label}</b><br>"
            "Cost: ₹%{value:,.2f}<br>"
            "Share: %{percent}"
            "<extra></extra>"
        )
    )

    return apply_chart_style(fig)


# ==========================================
# 3. CPU UTILIZATION HISTOGRAM
# ==========================================

def cpu_chart(df):

    fig = px.histogram(
        df,
        x="CPU Utilization (%)",
        nbins=30,
        title="CPU Utilization Distribution",
        color_discrete_sequence=["#3b82f6"],
        labels={
            "CPU Utilization (%)": "CPU Usage (%)",
            "count": "Number of Records"
        }
    )

    fig.update_traces(
        marker_line_color="#93c5fd",
        marker_line_width=0.5,
        hovertemplate=(
            "CPU: %{x:.2f}%<br>"
            "Records: %{y}"
            "<extra></extra>"
        )
    )

    return apply_chart_style(fig)


# ==========================================
# 4. MEMORY UTILIZATION HISTOGRAM
# ==========================================

def memory_chart(df):

    fig = px.histogram(
        df,
        x="Memory Utilization (%)",
        nbins=30,
        title="Memory Utilization Distribution",
        color_discrete_sequence=["#a78bfa"],
        labels={
            "Memory Utilization (%)": "Memory Usage (%)",
            "count": "Number of Records"
        }
    )

    fig.update_traces(
        marker_line_color="#c4b5fd",
        marker_line_width=0.5,
        hovertemplate=(
            "Memory: %{x:.2f}%<br>"
            "Records: %{y}"
            "<extra></extra>"
        )
    )

    return apply_chart_style(fig)


# ==========================================
# 5. FUTURE COST FORECAST LINE CHART
# ==========================================

def forecast_chart(forecast):

    fig = px.line(
        forecast,
        x="Date",
        y="Predicted Cost (INR)",
        markers=True,
        title="Next 30 Days Cloud Cost Prediction",
        labels={
            "Date": "Forecast Date",
            "Predicted Cost (INR)": "Predicted Cost (₹)"
        }
    )

    fig.update_traces(
        line=dict(
            color="#60a5fa",
            width=3
        ),
        marker=dict(
            size=7,
            color="#a78bfa"
        ),
        hovertemplate=(
            "Date: %{x|%d %b %Y}<br>"
            "Predicted Cost: ₹%{y:,.2f}"
            "<extra></extra>"
        )
    )

    return apply_chart_style(fig, height=450)


# ==========================================
# 6. CPU VS MEMORY SCATTER CHART
# ==========================================

def utilization_scatter_chart(df):

    fig = px.scatter(
        df,
        x="CPU Utilization (%)",
        y="Memory Utilization (%)",
        color="Service Name",
        hover_data=["Resource ID"],
        title="CPU vs Memory Utilization",
        opacity=0.7,
        labels={
            "CPU Utilization (%)": "CPU Usage (%)",
            "Memory Utilization (%)": "Memory Usage (%)"
        }
    )

    fig.update_traces(
        marker=dict(size=8),
        hovertemplate=(
            "CPU: %{x:.2f}%<br>"
            "Memory: %{y:.2f}%<br>"
            "Service: %{fullData.name}"
            "<extra></extra>"
        )
    )

    return apply_chart_style(fig, height=500)
