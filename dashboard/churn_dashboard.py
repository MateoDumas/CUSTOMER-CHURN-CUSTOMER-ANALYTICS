"""
Interactive Plotly Dashboard - Customer Churn & Customer Analytics
Run with: python dashboard/churn_dashboard.py
"""

import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.express as px
import os


COLORS = {
    "churned": "#e74c3c",
    "active": "#2ecc71",
    "primary": "#3498db",
    "secondary": "#9b59b6",
    "accent": "#f39c12",
    "dark": "#2c3e50",
    "bg": "#fafafa",
}


def load_data():
    base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "processed")
    seg_path = f"{base}/master_dataset_segmented.csv"
    if os.path.exists(seg_path):
        df = pd.read_csv(seg_path)
    else:
        df = pd.read_csv(f"{base}/master_dataset.csv")
    return df


def create_dashboard(df):
    churned = df[df["churn"] == 1]
    active = df[df["churn"] == 0]

    total = len(df)
    n_churned = len(churned)
    n_active = len(active)
    churn_rate = n_churned / total * 100
    retention_rate = n_active / total * 100
    avg_value = df["monthly_fee"].mean()

    # --- KPI Section ---
    fig = make_subplots(
        rows=4, cols=3,
        subplot_titles=(
            "Total Customers", "Active Customers", "Churned Customers",
            "Churn Rate", "Retention Rate", "Avg Customer Value",
            "Churn by Subscription Type", "Churn by Age Group", "Churn by Satisfaction",
            "Churn by Tenure", "Churn by Purchase Frequency", "Customer Segments",
        ),
        specs=[
            [{"type": "indicator"}, {"type": "indicator"}, {"type": "indicator"}],
            [{"type": "indicator"}, {"type": "indicator"}, {"type": "indicator"}],
            [{"type": "bar"}, {"type": "bar"}, {"type": "bar"}],
            [{"type": "bar"}, {"type": "bar"}, {"type": "pie"}],
        ],
        vertical_spacing=0.08,
        horizontal_spacing=0.06,
    )

    # KPI Indicators
    fig.add_trace(go.Indicator(
        mode="number", value=total,
        number={"font": {"size": 36, "color": COLORS["dark"]}},
    ), row=1, col=1)

    fig.add_trace(go.Indicator(
        mode="number", value=n_active,
        number={"font": {"size": 36, "color": COLORS["active"]}},
    ), row=1, col=2)

    fig.add_trace(go.Indicator(
        mode="number", value=n_churned,
        number={"font": {"size": 36, "color": COLORS["churned"]}},
    ), row=1, col=3)

    fig.add_trace(go.Indicator(
        mode="number", value=round(churn_rate, 1),
        number={"suffix": "%", "font": {"size": 36, "color": COLORS["churned"]}},
    ), row=2, col=1)

    fig.add_trace(go.Indicator(
        mode="number", value=round(retention_rate, 1),
        number={"suffix": "%", "font": {"size": 36, "color": COLORS["active"]}},
    ), row=2, col=2)

    fig.add_trace(go.Indicator(
        mode="number", value=round(avg_value, 2),
        number={"prefix": "$", "font": {"size": 36, "color": COLORS["primary"]}},
    ), row=2, col=3)

    # Churn by Subscription
    sub_churn = df.groupby("subscription_type")["churn"].mean() * 100
    sub_churn = sub_churn.sort_values(ascending=False)
    fig.add_trace(go.Bar(
        x=sub_churn.index, y=sub_churn.values,
        marker_color=COLORS["primary"], text=[f"{v:.1f}%" for v in sub_churn.values],
        textposition="auto", showlegend=False,
    ), row=3, col=1)

    # Churn by Age Group
    df_copy = df.copy()
    df_copy["age_group"] = pd.cut(df_copy["age"], bins=[0, 25, 35, 45, 55, 100],
                                   labels=["18-25", "26-35", "36-45", "46-55", "56+"])
    age_churn = df_copy.groupby("age_group", observed=True)["churn"].mean() * 100
    fig.add_trace(go.Bar(
        x=age_churn.index.astype(str), y=age_churn.values,
        marker_color=COLORS["secondary"], text=[f"{v:.1f}%" for v in age_churn.values],
        textposition="auto", showlegend=False,
    ), row=3, col=2)

    # Churn by Satisfaction
    df_copy["sat_bin"] = pd.cut(df_copy["satisfaction_score"], bins=[0, 3, 5, 7, 10],
                                 labels=["1-3", "3-5", "5-7", "7-10"])
    sat_churn = df_copy.groupby("sat_bin", observed=True)["churn"].mean() * 100
    fig.add_trace(go.Bar(
        x=sat_churn.index.astype(str), y=sat_churn.values,
        marker_color=COLORS["churned"], text=[f"{v:.1f}%" for v in sat_churn.values],
        textposition="auto", showlegend=False,
    ), row=3, col=3)

    # Churn by Tenure
    tenure_bins = pd.cut(df["tenure_months"], bins=6)
    tenure_churn = df.groupby(tenure_bins, observed=True)["churn"].mean() * 100
    fig.add_trace(go.Bar(
        x=[str(x) for x in tenure_churn.index], y=tenure_churn.values,
        marker_color=COLORS["accent"], text=[f"{v:.1f}%" for v in tenure_churn.values],
        textposition="auto", showlegend=False,
    ), row=4, col=1)

    # Churn by Purchase Frequency
    freq_bins = pd.cut(df["purchase_frequency"], bins=6)
    freq_churn = df.groupby(freq_bins, observed=True)["churn"].mean() * 100
    fig.add_trace(go.Bar(
        x=[str(x) for x in freq_churn.index], y=freq_churn.values,
        marker_color=COLORS["primary"], text=[f"{v:.1f}%" for v in freq_churn.values],
        textposition="auto", showlegend=False,
    ), row=4, col=2)

    # Segment Pie
    seg_counts = df["segment"].value_counts()
    seg_colors = {
        "VIP": "#f1c40f", "Loyal": COLORS["active"], "Regular": COLORS["primary"],
        "At Risk": COLORS["accent"], "Churned": COLORS["churned"],
    }
    fig.add_trace(go.Pie(
        labels=seg_counts.index, values=seg_counts.values,
        marker_colors=[seg_colors.get(s, "#95a5a6") for s in seg_counts.index],
        textinfo="label+percent", hole=0.3,
    ), row=4, col=3)

    fig.update_layout(
        title={
            "text": "Customer Churn & Analytics Dashboard",
            "x": 0.5, "xanchor": "center",
            "font": {"size": 24, "color": COLORS["dark"]},
        },
        height=1200,
        width=1400,
        template="plotly_white",
        showlegend=False,
        font={"family": "Arial, sans-serif"},
    )

    fig.update_xaxes(tickangle=45, row=3, col=1)
    fig.update_xaxes(tickangle=45, row=3, col=2)
    fig.update_xaxes(tickangle=45, row=4, col=1)
    fig.update_xaxes(tickangle=45, row=4, col=2)

    return fig


def create_filtered_dashboard(df):
    """Create an interactive dashboard with Plotly dropdown filters."""
    fig = go.Figure()

    segments = ["All"] + sorted(df["segment"].unique().tolist())
    subscriptions = ["All"] + sorted(df["subscription_type"].dropna().unique().tolist())

    def make_traces(data, suffix=""):
        churned = data[data["churn"] == 1]
        active = data[data["churn"] == 0]
        total = len(data)
        n_churned = len(churned)
        n_active = len(active)
        churn_rate = n_churned / total * 100 if total > 0 else 0

        return {
            "total": total, "active": n_active, "churned": n_churned,
            "churn_rate": round(churn_rate, 1),
            "avg_value": round(data["monthly_fee"].mean(), 2),
            "avg_satisfaction": round(data["satisfaction_score"].mean(), 2),
        }

    base_stats = make_traces(df)

    fig.add_trace(go.Bar(
        x=["Total Customers", "Active", "Churned"],
        y=[base_stats["total"], base_stats["active"], base_stats["churned"]],
        marker_color=[COLORS["dark"], COLORS["active"], COLORS["churned"]],
        text=[
            f"{base_stats['total']:,}", f"{base_stats['active']:,}", f"{base_stats['churned']:,}"
        ],
        textposition="auto",
        name="Customer Overview",
        visible=True,
    ))

    sub_churn = df.groupby("subscription_type")["churn"].mean() * 100
    sub_churn = sub_churn.sort_values(ascending=False)
    fig.add_trace(go.Bar(
        x=sub_churn.index, y=sub_churn.values,
        marker_color=COLORS["primary"],
        text=[f"{v:.1f}%" for v in sub_churn.values],
        textposition="auto",
        name="Churn by Subscription",
        visible=False,
    ))

    sat_bins = pd.cut(df["satisfaction_score"], bins=[0, 3, 5, 7, 10],
                       labels=["1-3", "3-5", "5-7", "7-10"])
    sat_churn = df.groupby(sat_bins, observed=True)["churn"].mean() * 100
    fig.add_trace(go.Bar(
        x=sat_churn.index.astype(str), y=sat_churn.values,
        marker_color=COLORS["churned"],
        text=[f"{v:.1f}%" for v in sat_churn.values],
        textposition="auto",
        name="Churn by Satisfaction",
        visible=False,
    ))

    tenure_bins = pd.cut(df["tenure_months"], bins=6)
    tenure_churn = df.groupby(tenure_bins, observed=True)["churn"].mean() * 100
    fig.add_trace(go.Bar(
        x=[str(x) for x in tenure_churn.index], y=tenure_churn.values,
        marker_color=COLORS["accent"],
        text=[f"{v:.1f}%" for v in tenure_churn.values],
        textposition="auto",
        name="Churn by Tenure",
        visible=False,
    ))

    seg_counts = df["segment"].value_counts()
    seg_colors_map = {
        "VIP": "#f1c40f", "Loyal": COLORS["active"], "Regular": COLORS["primary"],
        "At Risk": COLORS["accent"], "Churned": COLORS["churned"],
    }
    fig.add_trace(go.Pie(
        labels=seg_counts.index, values=seg_counts.values,
        marker_colors=[seg_colors_map.get(s, "#95a5a6") for s in seg_counts.index],
        textinfo="label+percent", hole=0.3,
        name="Segments",
        visible=False,
    ))

    fig.update_layout(
        title={
            "text": f"Customer Churn Dashboard | {base_stats['total']:,} Customers | "
                    f"Churn Rate: {base_stats['churn_rate']}%",
            "x": 0.5, "xanchor": "center",
            "font": {"size": 20, "color": COLORS["dark"]},
        },
        height=600,
        width=1000,
        template="plotly_white",
        font={"family": "Arial, sans-serif"},
        updatemenus=[
            {
                "type": "dropdown",
                "direction": "down",
                "x": 0.0, "y": 1.18,
                "xanchor": "left", "yanchor": "top",
                "buttons": [
                    {
                        "label": view,
                        "method": "update",
                        "args": [
                            {"visible": [i == idx for i in range(5)]},
                            {"title": f"Customer Churn Dashboard - {view}"},
                        ],
                    }
                    for idx, view in enumerate([
                        "Customer Overview", "Churn by Subscription",
                        "Churn by Satisfaction", "Churn by Tenure", "Customer Segments",
                    ])
                ],
            },
        ],
    )

    return fig


def main():
    df = load_data()

    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "reports")
    os.makedirs(out_path, exist_ok=True)

    print("Generating static dashboard...")
    fig_static = create_dashboard(df)
    fig_static.write_html(f"{out_path}/dashboard_static.html")
    try:
        fig_static.write_image(f"{out_path}/dashboard_static.png", scale=2)
    except Exception as e:
        print(f"  (PNG export skipped: {e})")
    print(f"  Saved: {out_path}/dashboard_static.html")

    print("Generating interactive dashboard...")
    fig_interactive = create_filtered_dashboard(df)
    fig_interactive.write_html(f"{out_path}/dashboard_interactive.html")
    print(f"  Saved: {out_path}/dashboard_interactive.html")

    print("\nDashboard generation complete!")


if __name__ == "__main__":
    main()
