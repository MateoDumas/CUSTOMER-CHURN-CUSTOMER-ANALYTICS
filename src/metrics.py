"""
Business Metrics Calculator - Customer Churn & Customer Analytics
Calculates key business KPIs for churn analysis.
"""

import pandas as pd
import numpy as np
from typing import Dict


class BusinessMetrics:
    """Calculates business metrics from the master dataset."""

    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        self.metrics = {}

    def calculate_all(self) -> Dict[str, float]:
        """Calculate all business metrics."""
        df = self.df

        total_customers = len(df)
        churned = df["churn"].sum()
        active = total_customers - churned

        self.metrics = {
            "total_customers": int(total_customers),
            "active_customers": int(active),
            "churned_customers": int(churned),
            "churn_rate": round(churned / total_customers * 100, 2),
            "retention_rate": round(active / total_customers * 100, 2),
            "avg_monthly_fee": round(df["monthly_fee"].mean(), 2),
            "median_monthly_fee": round(df["monthly_fee"].median(), 2),
            "avg_total_spend": round(df["total_spend"].mean(), 2),
            "median_total_spend": round(df["total_spend"].median(), 2),
            "avg_purchase_frequency": round(df["purchase_frequency"].mean(), 2),
            "median_purchase_frequency": round(df["purchase_frequency"].median(), 2),
            "avg_satisfaction": round(df["satisfaction_score"].mean(), 2),
            "median_satisfaction": round(df["satisfaction_score"].median(), 2),
            "avg_tenure_months": round(df["tenure_months"].mean(), 2),
            "median_tenure_months": round(df["tenure_months"].median(), 2),
            "avg_support_tickets": round(df["support_tickets"].mean(), 2),
            "total_revenue": round(df["monthly_fee"].sum(), 2),
            "avg_revenue_per_customer": round(df["monthly_fee"].mean(), 2),
            "support_ticket_rate": round(
                (df["support_tickets"] > 0).sum() / total_customers * 100, 2
            ),
        }

        df_active = df[df["churn"] == 0]
        df_churned = df[df["churn"] == 1]

        self.metrics["active_avg_spend"] = round(df_active["total_spend"].mean(), 2)
        self.metrics["churned_avg_spend"] = round(df_churned["total_spend"].mean(), 2)
        self.metrics["active_avg_satisfaction"] = round(
            df_active["satisfaction_score"].mean(), 2
        )
        self.metrics["churned_avg_satisfaction"] = round(
            df_churned["satisfaction_score"].mean(), 2
        )
        self.metrics["active_avg_tenure_months"] = round(
            df_active["tenure_months"].mean(), 2
        )
        self.metrics["churned_avg_tenure_months"] = round(
            df_churned["tenure_months"].mean(), 2
        )
        self.metrics["active_avg_tickets"] = round(
            df_active["support_tickets"].mean(), 2
        )
        self.metrics["churned_avg_tickets"] = round(
            df_churned["support_tickets"].mean(), 2
        )
        self.metrics["active_avg_freq"] = round(
            df_active["purchase_frequency"].mean(), 2
        )
        self.metrics["churned_avg_freq"] = round(
            df_churned["purchase_frequency"].mean(), 2
        )

        return self.metrics

    def get_churn_by_category(self, column: str) -> pd.DataFrame:
        """Calculate churn rate grouped by a categorical column."""
        result = self.df.groupby(column).agg(
            total_customers=("churn", "count"),
            churned=("churn", "sum"),
            avg_spend=("total_spend", "mean"),
            avg_satisfaction=("satisfaction_score", "mean"),
            avg_tenure=("tenure_months", "mean"),
        ).reset_index()

        result["churn_rate"] = (result["churned"] / result["total_customers"] * 100).round(2)
        result["retention_rate"] = (100 - result["churn_rate"]).round(2)
        return result

    def get_churn_by_numeric_bin(self, column: str, bins: int = 5) -> pd.DataFrame:
        """Calculate churn rate grouped by binned numeric column."""
        df = self.df.copy()
        df[f"{column}_bin"] = pd.cut(df[column], bins=bins)

        result = df.groupby(f"{column}_bin", observed=True).agg(
            total_customers=("churn", "count"),
            churned=("churn", "sum"),
            avg_spend=("total_spend", "mean"),
            avg_satisfaction=("satisfaction_score", "mean"),
        ).reset_index()

        result["churn_rate"] = (result["churned"] / result["total_customers"] * 100).round(2)
        return result

    def get_segment_metrics(self, segment_col: str = "segment") -> pd.DataFrame:
        """Calculate metrics per customer segment."""
        result = self.df.groupby(segment_col).agg(
            total_customers=("churn", "count"),
            churned=("churn", "sum"),
            avg_monthly_fee=("monthly_fee", "mean"),
            avg_total_spend=("total_spend", "mean"),
            avg_satisfaction=("satisfaction_score", "mean"),
            avg_tenure=("tenure_months", "mean"),
            avg_tickets=("support_tickets", "mean"),
            avg_frequency=("purchase_frequency", "mean"),
        ).reset_index()

        result["churn_rate"] = (result["churned"] / result["total_customers"] * 100).round(2)
        result["total_revenue"] = (result["avg_monthly_fee"] * result["total_customers"]).round(2)
        return result

    def print_metrics(self):
        """Print formatted metrics report."""
        if not self.metrics:
            self.calculate_all()

        m = self.metrics
        print("=" * 60)
        print("BUSINESS METRICS REPORT")
        print("=" * 60)

        print(f"\n{'-' * 40}")
        print("CUSTOMER BASE")
        print(f"{'-' * 40}")
        print(f"  Total Customers:     {m['total_customers']:,}")
        print(f"  Active Customers:    {m['active_customers']:,}")
        print(f"  Churned Customers:   {m['churned_customers']:,}")

        print(f"\n{'-' * 40}")
        print("CHURN & RETENTION")
        print(f"{'-' * 40}")
        print(f"  Churn Rate:          {m['churn_rate']}%")
        print(f"  Retention Rate:      {m['retention_rate']}%")

        print(f"\n{'-' * 40}")
        print("REVENUE")
        print(f"{'-' * 40}")
        print(f"  Total Revenue:       ${m['total_revenue']:,.2f}")
        print(f"  Avg Monthly Fee:     ${m['avg_monthly_fee']:,.2f}")
        print(f"  Avg Total Spend:     ${m['avg_total_spend']:,.2f}")
        print(f"  Median Total Spend:  ${m['median_total_spend']:,.2f}")

        print(f"\n{'-' * 40}")
        print("ENGAGEMENT")
        print(f"{'-' * 40}")
        print(f"  Avg Purchase Freq:   {m['avg_purchase_frequency']}")
        print(f"  Avg Satisfaction:    {m['avg_satisfaction']}/10")
        print(f"  Avg Tenure:          {m['avg_tenure_months']} months")
        print(f"  Avg Support Tickets: {m['avg_support_tickets']}")
        print(f"  Support Ticket Rate: {m['support_ticket_rate']}%")

        print(f"\n{'-' * 40}")
        print("ACTIVE vs CHURNED COMPARISON")
        print(f"{'-' * 40}")
        print(f"  {'Metric':<25} {'Active':>12} {'Churned':>12}")
        print(f"  {'-'*25} {'-'*12} {'-'*12}")
        print(f"  {'Avg Total Spend':<25} ${m['active_avg_spend']:>10,.2f} ${m['churned_avg_spend']:>10,.2f}")
        print(f"  {'Avg Satisfaction':<25} {m['active_avg_satisfaction']:>11} {m['churned_avg_satisfaction']:>11}")
        print(f"  {'Avg Tenure (months)':<25} {m['active_avg_tenure_months']:>11} {m['churned_avg_tenure_months']:>11}")
        print(f"  {'Avg Support Tickets':<25} {m['active_avg_tickets']:>11} {m['churned_avg_tickets']:>11}")
        print(f"  {'Avg Purchase Freq':<25} {m['active_avg_freq']:>11} {m['churned_avg_freq']:>11}")


if __name__ == "__main__":
    import os

    base_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "processed")
    df = pd.read_csv(f"{base_path}/master_dataset.csv")

    metrics = BusinessMetrics(df)
    metrics.calculate_all()
    metrics.print_metrics()
