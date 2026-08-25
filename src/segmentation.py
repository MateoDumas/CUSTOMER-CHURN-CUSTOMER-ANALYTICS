"""
Customer Segmentation - Customer Churn & Customer Analytics
Segments customers based on behavioral and value-based criteria.
"""

import pandas as pd
import numpy as np
from typing import Dict


class CustomerSegmentation:
    """Segments customers into behavioral categories."""

    SEGMENT_DESCRIPTIONS = {
        "VIP": "High spend, high frequency, high satisfaction. Best customers.",
        "Loyal": "Consistent customers with good tenure and moderate-to-high engagement.",
        "Regular": "Average customers with typical behavior patterns.",
        "At Risk": "Declining engagement, lower satisfaction, potential churn candidates.",
        "Churned": "Customers who have already churned.",
    }

    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        self.segment_rules = {}

    def segment_by_behavior(self) -> pd.DataFrame:
        """Assign segments based on multi-factor behavioral analysis."""
        df = self.df.copy()

        df["segment"] = "Regular"

        # Churned customers
        df.loc[df["churn"] == 1, "segment"] = "Churned"

        # VIP: top 20% spend AND high satisfaction AND low churn risk
        spend_p80 = df["total_spend"].quantile(0.80)
        freq_p70 = df["purchase_frequency"].quantile(0.70)
        df.loc[
            (df["churn"] == 0)
            & (df["total_spend"] >= spend_p80)
            & (df["purchase_frequency"] >= freq_p70)
            & (df["satisfaction_score"] >= 7),
            "segment",
        ] = "VIP"

        # Loyal: above median spend, decent tenure, not churned
        spend_median = df["total_spend"].quantile(0.50)
        tenure_median = df["tenure_months"].quantile(0.50)
        df.loc[
            (df["churn"] == 0)
            & (df["total_spend"] >= spend_median)
            & (df["tenure_months"] >= tenure_median)
            & (df["satisfaction_score"] >= 6)
            & (df["segment"] == "Regular"),
            "segment",
        ] = "Loyal"

        # At Risk: low satisfaction, high tickets, low frequency, not churned
        satisfaction_p30 = df["satisfaction_score"].quantile(0.30)
        tickets_p70 = df["support_tickets"].quantile(0.70)
        freq_p30 = df["purchase_frequency"].quantile(0.30)
        df.loc[
            (df["churn"] == 0)
            & (
                (df["satisfaction_score"] <= satisfaction_p30)
                | (df["support_tickets"] >= tickets_p70)
                | (df["purchase_frequency"] <= freq_p30)
            )
            & (df["segment"] == "Regular"),
            "segment",
        ] = "At Risk"

        self.segment_rules = {
            "VIP": {
                "condition": f"Top 20% spend (>= ${spend_p80:,.2f}), "
                f"Top 30% frequency (>= {freq_p70}), "
                f"Satisfaction >= 7",
            },
            "Loyal": {
                "condition": f"Spend >= median (${spend_median:,.2f}), "
                f"Tenure >= median ({tenure_median} months), "
                f"Satisfaction >= 6, Not already VIP",
            },
            "At Risk": {
                "condition": f"Satisfaction <= 30th pct ({satisfaction_p30}), "
                f"OR Support tickets >= 70th pct ({tickets_p70}), "
                f"OR Purchase freq <= 30th pct ({freq_p30})",
            },
            "Churned": {"condition": "churn == 1"},
            "Regular": {"condition": "Does not meet any of the above criteria"},
        }

        self.df = df
        return df

    def get_segment_summary(self) -> pd.DataFrame:
        """Generate summary statistics per segment."""
        df = self.df

        summary = df.groupby("segment").agg(
            count=("churn", "count"),
            churn_rate=("churn", "mean"),
            avg_monthly_fee=("monthly_fee", "mean"),
            avg_total_spend=("total_spend", "mean"),
            median_total_spend=("total_spend", "median"),
            avg_satisfaction=("satisfaction_score", "mean"),
            avg_tenure_months=("tenure_months", "mean"),
            avg_tickets=("support_tickets", "mean"),
            avg_frequency=("purchase_frequency", "mean"),
            total_revenue=("monthly_fee", "sum"),
        ).reset_index()

        summary["churn_rate"] = (summary["churn_rate"] * 100).round(2)
        summary["pct_of_total"] = (summary["count"] / summary["count"].sum() * 100).round(2)

        for col in ["avg_monthly_fee", "avg_total_spend", "median_total_spend",
                     "avg_satisfaction", "avg_tenure_months", "avg_tickets",
                     "avg_frequency", "total_revenue"]:
            summary[col] = summary[col].round(2)

        return summary.sort_values("total_revenue", ascending=False)

    def print_segment_rules(self):
        """Print the segmentation rules used."""
        print("=" * 60)
        print("CUSTOMER SEGMENTATION RULES")
        print("=" * 60)
        for segment, desc in self.SEGMENT_DESCRIPTIONS.items():
            print(f"\n  {segment}")
            print(f"  Description: {desc}")
            if segment in self.segment_rules:
                print(f"  Rule: {self.segment_rules[segment]['condition']}")
        print()


if __name__ == "__main__":
    import os

    base_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "processed")
    df = pd.read_csv(f"{base_path}/master_dataset.csv")

    seg = CustomerSegmentation(df)
    seg.segment_by_behavior()
    seg.print_segment_rules()

    summary = seg.get_segment_summary()
    print("\nSegment Summary:")
    print(summary.to_string(index=False))
