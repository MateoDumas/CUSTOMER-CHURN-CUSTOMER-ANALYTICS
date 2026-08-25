"""
Visualization Module - Customer Churn & Customer Analytics
Generates publication-quality charts for analysis.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
from typing import Optional

sns.set_theme(style="whitegrid", palette="muted", font_scale=1.1)
COLORS = {
    "churned": "#e74c3c",
    "active": "#2ecc71",
    "primary": "#3498db",
    "secondary": "#9b59b6",
    "accent": "#f39c12",
    "dark": "#2c3e50",
    "light": "#ecf0f1",
}


class Visualizer:
    """Creates visualizations for churn analysis."""

    def __init__(self, save_path: str = "reports"):
        self.save_path = save_path

    def _save(self, filename: str, fig):
        fig.savefig(
            f"{self.save_path}/{filename}.png",
            dpi=150,
            bbox_inches="tight",
            facecolor="white",
        )
        plt.close(fig)

    def plot_churn_distribution(self, df: pd.DataFrame):
        """Plot overall churn distribution."""
        fig, axes = plt.subplots(1, 2, figsize=(14, 5))

        counts = df["churn"].value_counts()
        labels = ["Active", "Churned"]
        colors = [COLORS["active"], COLORS["churned"]]

        axes[0].pie(
            counts.values,
            labels=labels,
            colors=colors,
            autopct="%1.1f%%",
            startangle=90,
            explode=(0, 0.05),
            shadow=True,
            textprops={"fontsize": 12},
        )
        axes[0].set_title("Customer Distribution", fontsize=14, fontweight="bold")

        axes[1].bar(labels, counts.values, color=colors, edgecolor="white", linewidth=2)
        axes[1].set_ylabel("Number of Customers", fontsize=12)
        axes[1].set_title("Customer Count by Status", fontsize=14, fontweight="bold")
        for i, v in enumerate(counts.values):
            axes[1].text(i, v + 20, f"{v:,}", ha="center", fontweight="bold", fontsize=12)

        plt.suptitle("Churn Overview", fontsize=16, fontweight="bold", y=1.02)
        plt.tight_layout()
        self._save("churn_distribution", fig)

    def plot_churn_by_age(self, df: pd.DataFrame):
        """Plot churn distribution by age groups."""
        df = df.copy()
        df["age_group"] = pd.cut(
            df["age"], bins=[0, 25, 35, 45, 55, 100],
            labels=["18-25", "26-35", "36-45", "46-55", "56+"],
        )

        fig, axes = plt.subplots(1, 2, figsize=(16, 6))

        ct = pd.crosstab(df["age_group"], df["churn"], normalize="index") * 100
        ct.columns = ["Active", "Churned"]
        ct.plot(kind="bar", stacked=True, color=[COLORS["active"], COLORS["churned"]],
                ax=axes[0], edgecolor="white")
        axes[0].set_title("Churn Rate by Age Group", fontsize=14, fontweight="bold")
        axes[0].set_ylabel("Percentage (%)")
        axes[0].set_xlabel("Age Group")
        axes[0].legend(title="Status")
        axes[0].tick_params(axis="x", rotation=45)

        sns.boxplot(data=df, x="churn", y="age", palette=[COLORS["active"], COLORS["churned"]],
                    ax=axes[1])
        axes[1].set_xticklabels(["Active", "Churned"])
        axes[1].set_title("Age Distribution by Churn Status", fontsize=14, fontweight="bold")
        axes[1].set_ylabel("Age")
        axes[1].set_xlabel("Status")

        plt.tight_layout()
        self._save("churn_by_age", fig)

    def plot_churn_by_subscription(self, df: pd.DataFrame):
        """Plot churn by subscription type."""
        fig, axes = plt.subplots(1, 2, figsize=(16, 6))

        ct = pd.crosstab(df["subscription_type"], df["churn"], normalize="index") * 100
        ct.columns = ["Active", "Churned"]
        ct = ct[["Churned", "Active"]]
        ct.plot(kind="barh", stacked=True, color=[COLORS["churned"], COLORS["active"]],
                ax=axes[0], edgecolor="white")
        axes[0].set_title("Churn Rate by Subscription Type", fontsize=14, fontweight="bold")
        axes[0].set_xlabel("Percentage (%)")
        axes[0].legend(title="Status")

        avg_fee = df.groupby(["subscription_type", "churn"])["monthly_fee"].mean().unstack()
        avg_fee.columns = ["Active", "Churned"]
        avg_fee.plot(kind="bar", color=[COLORS["active"], COLORS["churned"]],
                     ax=axes[1], edgecolor="white")
        axes[1].set_title("Avg Monthly Fee by Subscription & Status", fontsize=14, fontweight="bold")
        axes[1].set_ylabel("Avg Monthly Fee ($)")
        axes[1].set_xlabel("Subscription Type")
        axes[1].tick_params(axis="x", rotation=45)
        axes[1].legend(title="Status")

        plt.tight_layout()
        self._save("churn_by_subscription", fig)

    def plot_churn_by_satisfaction(self, df: pd.DataFrame):
        """Plot churn by satisfaction score."""
        fig, axes = plt.subplots(1, 2, figsize=(16, 6))

        df["sat_bin"] = pd.cut(
            df["satisfaction_score"], bins=[0, 3, 5, 7, 9, 10],
            labels=["1-3", "3-5", "5-7", "7-9", "9-10"],
        )

        churn_by_sat = df.groupby("sat_bin", observed=True)["churn"].mean() * 100
        churn_by_sat.plot(
            kind="bar", color=COLORS["churned"], edgecolor="white", ax=axes[0]
        )
        axes[0].set_title("Churn Rate by Satisfaction Score", fontsize=14, fontweight="bold")
        axes[0].set_ylabel("Churn Rate (%)")
        axes[0].set_xlabel("Satisfaction Score Range")
        axes[0].tick_params(axis="x", rotation=45)

        sns.violinplot(
            data=df, x="churn", y="satisfaction_score",
            palette=[COLORS["active"], COLORS["churned"]], ax=axes[1],
            inner="quartile",
        )
        axes[1].set_xticklabels(["Active", "Churned"])
        axes[1].set_title("Satisfaction Distribution by Status", fontsize=14, fontweight="bold")
        axes[1].set_ylabel("Satisfaction Score")
        axes[1].set_xlabel("Status")

        plt.tight_layout()
        self._save("churn_by_satisfaction", fig)

    def plot_churn_by_tenure(self, df: pd.DataFrame):
        """Plot churn by customer tenure."""
        fig, axes = plt.subplots(1, 2, figsize=(16, 6))

        df["tenure_bin"] = pd.cut(
            df["tenure_months"], bins=8,
        )

        churn_by_tenure = df.groupby("tenure_bin", observed=True)["churn"].mean() * 100
        churn_by_tenure.plot(
            kind="bar", color=COLORS["primary"], edgecolor="white", ax=axes[0]
        )
        axes[0].set_title("Churn Rate by Tenure", fontsize=14, fontweight="bold")
        axes[0].set_ylabel("Churn Rate (%)")
        axes[0].set_xlabel("Tenure (Months)")
        axes[0].tick_params(axis="x", rotation=45)

        sns.kdeplot(
            data=df[df["churn"] == 0], x="tenure_months",
            fill=True, alpha=0.5, color=COLORS["active"], label="Active", ax=axes[1],
        )
        sns.kdeplot(
            data=df[df["churn"] == 1], x="tenure_months",
            fill=True, alpha=0.5, color=COLORS["churned"], label="Churned", ax=axes[1],
        )
        axes[1].set_title("Tenure Distribution by Status", fontsize=14, fontweight="bold")
        axes[1].set_xlabel("Tenure (Months)")
        axes[1].legend()

        plt.tight_layout()
        self._save("churn_by_tenure", fig)

    def plot_churn_by_spending(self, df: pd.DataFrame):
        """Plot churn by total spending."""
        fig, axes = plt.subplots(1, 2, figsize=(16, 6))

        df["spend_bin"] = pd.qcut(df["total_spend"], q=5, duplicates="drop")

        churn_by_spend = df.groupby("spend_bin", observed=True)["churn"].mean() * 100
        churn_by_spend.plot(
            kind="bar", color=COLORS["accent"], edgecolor="white", ax=axes[0]
        )
        axes[0].set_title("Churn Rate by Total Spending", fontsize=14, fontweight="bold")
        axes[0].set_ylabel("Churn Rate (%)")
        axes[0].set_xlabel("Total Spending Range")
        axes[0].tick_params(axis="x", rotation=45)

        sns.kdeplot(
            data=df[df["churn"] == 0], x="total_spend",
            fill=True, alpha=0.5, color=COLORS["active"], label="Active", ax=axes[1],
        )
        sns.kdeplot(
            data=df[df["churn"] == 1], x="total_spend",
            fill=True, alpha=0.5, color=COLORS["churned"], label="Churned", ax=axes[1],
        )
        axes[1].set_title("Spending Distribution by Status", fontsize=14, fontweight="bold")
        axes[1].set_xlabel("Total Spend ($)")
        axes[1].set_xlim(0, df["total_spend"].quantile(0.99))
        axes[1].legend()

        plt.tight_layout()
        self._save("churn_by_spending", fig)

    def plot_churn_by_tickets(self, df: pd.DataFrame):
        """Plot churn by support tickets."""
        fig, axes = plt.subplots(1, 2, figsize=(16, 6))

        churn_by_tickets = df.groupby("support_tickets")["churn"].mean() * 100
        churn_by_tickets.plot(
            kind="bar", color=COLORS["secondary"], edgecolor="white", ax=axes[0]
        )
        axes[0].set_title("Churn Rate by Number of Support Tickets", fontsize=14, fontweight="bold")
        axes[0].set_ylabel("Churn Rate (%)")
        axes[0].set_xlabel("Number of Support Tickets")

        sns.boxplot(
            data=df, x="churn", y="support_tickets",
            palette=[COLORS["active"], COLORS["churned"]], ax=axes[1],
        )
        axes[1].set_xticklabels(["Active", "Churned"])
        axes[1].set_title("Support Tickets by Status", fontsize=14, fontweight="bold")
        axes[1].set_ylabel("Number of Support Tickets")
        axes[1].set_xlabel("Status")

        plt.tight_layout()
        self._save("churn_by_tickets", fig)

    def plot_churn_by_frequency(self, df: pd.DataFrame):
        """Plot churn by purchase frequency."""
        fig, axes = plt.subplots(1, 2, figsize=(16, 6))

        freq_bins = pd.cut(df["purchase_frequency"], bins=8)
        churn_by_freq = df.groupby(freq_bins, observed=True)["churn"].mean() * 100
        churn_by_freq.plot(
            kind="bar", color=COLORS["primary"], edgecolor="white", ax=axes[0]
        )
        axes[0].set_title("Churn Rate by Purchase Frequency", fontsize=14, fontweight="bold")
        axes[0].set_ylabel("Churn Rate (%)")
        axes[0].set_xlabel("Purchase Frequency Range")
        axes[0].tick_params(axis="x", rotation=45)

        sns.kdeplot(
            data=df[df["churn"] == 0], x="purchase_frequency",
            fill=True, alpha=0.5, color=COLORS["active"], label="Active", ax=axes[1],
        )
        sns.kdeplot(
            data=df[df["churn"] == 1], x="purchase_frequency",
            fill=True, alpha=0.5, color=COLORS["churned"], label="Churned", ax=axes[1],
        )
        axes[1].set_title("Purchase Frequency Distribution", fontsize=14, fontweight="bold")
        axes[1].set_xlabel("Purchase Frequency")
        axes[1].legend()

        plt.tight_layout()
        self._save("churn_by_frequency", fig)

    def plot_correlation_matrix(self, df: pd.DataFrame, columns: list):
        """Plot correlation heatmap."""
        fig, ax = plt.subplots(figsize=(12, 10))

        corr = df[columns].corr()
        mask = np.triu(np.ones_like(corr, dtype=bool))

        sns.heatmap(
            corr,
            mask=mask,
            annot=True,
            fmt=".2f",
            cmap="RdBu_r",
            center=0,
            vmin=-1,
            vmax=1,
            square=True,
            linewidths=0.5,
            ax=ax,
            cbar_kws={"label": "Correlation Coefficient"},
        )
        ax.set_title("Correlation Matrix", fontsize=16, fontweight="bold", pad=20)

        plt.tight_layout()
        self._save("correlation_matrix", fig)

    def plot_segment_overview(self, df: pd.DataFrame):
        """Plot customer segment overview."""
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))

        segment_counts = df["segment"].value_counts()
        segment_colors = {
            "VIP": "#f1c40f",
            "Loyal": COLORS["active"],
            "Regular": COLORS["primary"],
            "At Risk": COLORS["accent"],
            "Churned": COLORS["churned"],
        }
        colors = [segment_colors.get(s, "#95a5a6") for s in segment_counts.index]

        segment_counts.plot(kind="pie", ax=axes[0, 0], colors=colors, autopct="%1.1f%%",
                            startangle=90, textprops={"fontsize": 11})
        axes[0, 0].set_title("Customer Distribution by Segment", fontsize=14, fontweight="bold")
        axes[0, 0].set_ylabel("")

        churn_by_seg = df.groupby("segment")["churn"].mean() * 100
        churn_by_seg = churn_by_seg.sort_values(ascending=True)
        churn_by_seg.plot(kind="barh", ax=axes[0, 1], color=[
            segment_colors.get(s, "#95a5a6") for s in churn_by_seg.index
        ], edgecolor="white")
        axes[0, 1].set_title("Churn Rate by Segment", fontsize=14, fontweight="bold")
        axes[0, 1].set_xlabel("Churn Rate (%)")

        revenue_by_seg = df.groupby("segment")["monthly_fee"].sum().sort_values(ascending=False)
        revenue_by_seg.plot(kind="bar", ax=axes[1, 0], color=[
            segment_colors.get(s, "#95a5a6") for s in revenue_by_seg.index
        ], edgecolor="white")
        axes[1, 0].set_title("Total Revenue by Segment", fontsize=14, fontweight="bold")
        axes[1, 0].set_ylabel("Total Revenue ($)")
        axes[1, 0].tick_params(axis="x", rotation=45)

        avg_satisfaction = df.groupby("segment")["satisfaction_score"].mean().sort_values(ascending=True)
        avg_satisfaction.plot(kind="barh", ax=axes[1, 1], color=[
            segment_colors.get(s, "#95a5a6") for s in avg_satisfaction.index
        ], edgecolor="white")
        axes[1, 1].set_title("Avg Satisfaction by Segment", fontsize=14, fontweight="bold")
        axes[1, 1].set_xlabel("Satisfaction Score")
        axes[1, 1].axvline(x=df["satisfaction_score"].mean(), color="red", linestyle="--",
                           alpha=0.7, label="Overall Avg")
        axes[1, 1].legend()

        plt.suptitle("Customer Segmentation Overview", fontsize=16, fontweight="bold", y=1.02)
        plt.tight_layout()
        self._save("segment_overview", fig)

    def plot_dashboard_charts(self, df: pd.DataFrame):
        """Create a comprehensive dashboard with all key charts."""
        fig = plt.figure(figsize=(24, 18))
        gs = fig.add_gridspec(3, 4, hspace=0.35, wspace=0.3)

        # KPI cards
        ax_kpi = fig.add_subplot(gs[0, :])
        ax_kpi.axis("off")
        total = len(df)
        churned = df["churn"].sum()
        active = total - churned
        churn_rate = churned / total * 100
        retention_rate = active / total * 100
        avg_value = df["monthly_fee"].mean()

        kpis = [
            (f"{total:,}", "Total\nCustomers"),
            (f"{active:,}", "Active\nCustomers"),
            (f"{churned:,}", "Churned\nCustomers"),
            (f"{churn_rate:.1f}%", "Churn\nRate"),
            (f"{retention_rate:.1f}%", "Retention\nRate"),
            (f"${avg_value:,.0f}", "Avg Customer\nValue"),
        ]

        for i, (value, label) in enumerate(kpis):
            x_pos = 0.08 + i * 0.16
            color = COLORS["churned"] if "Churn" in label and "Rate" in label else COLORS["dark"]
            ax_kpi.text(x_pos, 0.7, value, fontsize=22, fontweight="bold",
                       ha="center", color=color)
            ax_kpi.text(x_pos, 0.3, label, fontsize=10, ha="center",
                       color="#7f8c8d")

        ax_kpi.set_title("Key Performance Indicators", fontsize=18, fontweight="bold", pad=20)

        # Churn by Age
        ax1 = fig.add_subplot(gs[1, 0])
        df_copy = df.copy()
        df_copy["age_group"] = pd.cut(df_copy["age"], bins=[0, 25, 35, 45, 55, 100],
                                       labels=["18-25", "26-35", "36-45", "46-55", "56+"])
        churn_age = df_copy.groupby("age_group", observed=True)["churn"].mean() * 100
        churn_age.plot(kind="bar", ax=ax1, color=COLORS["primary"], edgecolor="white")
        ax1.set_title("Churn by Age", fontsize=12, fontweight="bold")
        ax1.set_ylabel("Churn Rate (%)")
        ax1.tick_params(axis="x", rotation=45)

        # Churn by Subscription
        ax2 = fig.add_subplot(gs[1, 1])
        churn_sub = df.groupby("subscription_type")["churn"].mean() * 100
        churn_sub.plot(kind="bar", ax=ax2, color=COLORS["secondary"], edgecolor="white")
        ax2.set_title("Churn by Subscription", fontsize=12, fontweight="bold")
        ax2.set_ylabel("Churn Rate (%)")
        ax2.tick_params(axis="x", rotation=45)

        # Churn by Satisfaction
        ax3 = fig.add_subplot(gs[1, 2])
        df_copy["sat_bin"] = pd.cut(df_copy["satisfaction_score"], bins=[0, 3, 5, 7, 10],
                                     labels=["1-3", "3-5", "5-7", "7-10"])
        churn_sat = df_copy.groupby("sat_bin", observed=True)["churn"].mean() * 100
        churn_sat.plot(kind="bar", ax=ax3, color=COLORS["churned"], edgecolor="white")
        ax3.set_title("Churn by Satisfaction", fontsize=12, fontweight="bold")
        ax3.set_ylabel("Churn Rate (%)")
        ax3.tick_params(axis="x", rotation=45)

        # Churn by Tenure
        ax4 = fig.add_subplot(gs[1, 3])
        tenure_bins = pd.cut(df["tenure_months"], bins=6)
        churn_tenure = df.groupby(tenure_bins, observed=True)["churn"].mean() * 100
        churn_tenure.plot(kind="bar", ax=ax4, color=COLORS["accent"], edgecolor="white")
        ax4.set_title("Churn by Tenure", fontsize=12, fontweight="bold")
        ax4.set_ylabel("Churn Rate (%)")
        ax4.tick_params(axis="x", rotation=45)

        # Segment distribution
        ax5 = fig.add_subplot(gs[2, 0:2])
        seg_counts = df["segment"].value_counts()
        seg_colors = {
            "VIP": "#f1c40f", "Loyal": COLORS["active"], "Regular": COLORS["primary"],
            "At Risk": COLORS["accent"], "Churned": COLORS["churned"],
        }
        seg_colors_list = [seg_colors.get(s, "#95a5a6") for s in seg_counts.index]
        seg_counts.plot(kind="bar", ax=ax5, color=seg_colors_list, edgecolor="white")
        ax5.set_title("Customer Segments", fontsize=12, fontweight="bold")
        ax5.set_ylabel("Count")
        ax5.tick_params(axis="x", rotation=45)

        # Spend distribution
        ax6 = fig.add_subplot(gs[2, 2:4])
        sns.kdeplot(
            data=df[df["churn"] == 0], x="total_spend",
            fill=True, alpha=0.5, color=COLORS["active"], label="Active", ax=ax6,
        )
        sns.kdeplot(
            data=df[df["churn"] == 1], x="total_spend",
            fill=True, alpha=0.5, color=COLORS["churned"], label="Churned", ax=ax6,
        )
        ax6.set_title("Spend Distribution", fontsize=12, fontweight="bold")
        ax6.set_xlabel("Total Spend ($)")
        ax6.set_xlim(0, df["total_spend"].quantile(0.98))
        ax6.legend()

        plt.suptitle("Customer Churn & Analytics Dashboard",
                     fontsize=20, fontweight="bold", y=1.01)
        self._save("full_dashboard", fig)
