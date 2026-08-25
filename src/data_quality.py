"""
Data Quality Analyzer - Customer Churn & Customer Analytics
Performs comprehensive data quality analysis on raw datasets.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, Any, List


class DataQualityAnalyzer:
    """Analyzes data quality issues across all datasets."""

    def __init__(self):
        self.quality_report = {}

    def load_datasets(self, base_path: str) -> Dict[str, pd.DataFrame]:
        """Load all raw datasets."""
        datasets = {
            "customers": pd.read_csv(f"{base_path}/customers.csv"),
            "subscriptions": pd.read_csv(f"{base_path}/subscriptions.csv"),
            "transactions": pd.read_csv(f"{base_path}/transactions.csv"),
            "support_tickets": pd.read_csv(f"{base_path}/support_tickets.csv"),
        }
        return datasets

    def analyze_dataset(self, name: str, df: pd.DataFrame) -> Dict[str, Any]:
        """Perform full quality analysis on a single dataset."""
        report = {
            "shape": df.shape,
            "memory_usage_mb": round(df.memory_usage(deep=True).sum() / 1024**2, 2),
            "columns": {},
            "duplicates": {
                "count": int(df.duplicated().sum()),
                "percentage": round(df.duplicated().sum() / len(df) * 100, 2),
            },
            "missing_values": {},
            "data_types": df.dtypes.to_dict(),
        }

        for col in df.columns:
            col_report = {
                "dtype": str(df[col].dtype),
                "null_count": int(df[col].isnull().sum()),
                "null_percentage": round(df[col].isnull().sum() / len(df) * 100, 2),
                "unique_count": int(df[col].nunique()),
            }

            if df[col].dtype in ["int64", "float64"]:
                col_report["min"] = float(df[col].min()) if not df[col].isnull().all() else None
                col_report["max"] = float(df[col].max()) if not df[col].isnull().all() else None
                col_report["mean"] = round(float(df[col].mean()), 2) if not df[col].isnull().all() else None
                col_report["std"] = round(float(df[col].std()), 2) if not df[col].isnull().all() else None
                col_report["negative_count"] = int((df[col] < 0).sum())
            elif df[col].dtype == "object":
                value_counts = df[col].value_counts()
                col_report["top_values"] = value_counts.head(5).to_dict()
                col_report["inconsistent_values"] = self._find_inconsistent_strings(df[col])

            report["columns"][col] = col_report

        report["missing_values"] = {
            col: {
                "count": int(df[col].isnull().sum()),
                "percentage": round(df[col].isnull().sum() / len(df) * 100, 2),
            }
            for col in df.columns
            if df[col].isnull().sum() > 0
        }

        return report

    def _find_inconsistent_strings(self, series: pd.Series) -> List[str]:
        """Find inconsistent string values (e.g., 'Male' vs 'male' vs 'M')."""
        if series.dtype != "object":
            return []

        non_null = series.dropna()
        if len(non_null) == 0:
            return []

        normalized = non_null.str.strip().str.lower()
        unique_normalized = normalized.unique()
        inconsistent = []

        for norm_val in unique_normalized:
            originals = non_null[normalized == norm_val].unique()
            if len(originals) > 1:
                inconsistent.append(list(originals))

        return inconsistent

    def plot_quality_summary(self, datasets: Dict[str, pd.DataFrame]):
        """Create visual summary of data quality issues."""
        fig, axes = plt.subplots(2, 2, figsize=(16, 10))
        fig.suptitle("Data Quality Summary Across Datasets", fontsize=16, fontweight="bold")

        for ax, (name, df) in zip(axes.flatten(), datasets.items()):
            missing_pct = (df.isnull().sum() / len(df) * 100).sort_values(ascending=True)
            colors = ["#e74c3c" if x > 0 else "#2ecc71" for x in missing_pct.values]

            missing_pct.plot(kind="barh", ax=ax, color=colors, edgecolor="white")
            ax.set_title(f"{name.replace('_', ' ').title()} - Missing Values %", fontsize=12)
            ax.set_xlabel("Percentage (%)")
            ax.axvline(x=5, color="red", linestyle="--", alpha=0.5, label="5% threshold")
            ax.legend()

        plt.tight_layout()
        plt.savefig("reports/data_quality_summary.png", dpi=150, bbox_inches="tight")
        plt.show()

    def generate_full_report(self, base_path: str) -> Dict[str, Any]:
        """Generate complete data quality report."""
        datasets = self.load_datasets(base_path)
        full_report = {}

        print("=" * 60)
        print("DATA QUALITY ANALYSIS REPORT")
        print("=" * 60)

        for name, df in datasets.items():
            print(f"\n{'-' * 50}")
            print(f"Dataset: {name.upper()}")
            print(f"{'-' * 50}")

            report = self.analyze_dataset(name, df)
            full_report[name] = report

            print(f"Shape: {report['shape'][0]} rows x {report['shape'][1]} columns")
            print(f"Memory: {report['memory_usage_mb']} MB")
            print(f"Duplicates: {report['duplicates']['count']} ({report['duplicates']['percentage']}%)")

            if report["missing_values"]:
                print("Missing Values:")
                for col, info in report["missing_values"].items():
                    print(f"  - {col}: {info['count']} ({info['percentage']}%)")
            else:
                print("Missing Values: None")

            print("\nColumn Details:")
            for col, info in report["columns"].items():
                issues = []
                if info["null_count"] > 0:
                    issues.append(f"nulls={info['null_count']}")
                if info.get("negative_count", 0) > 0:
                    issues.append(f"negatives={info['negative_count']}")
                if info.get("inconsistent_values"):
                    issues.append(f"inconsistent={len(info['inconsistent_values'])}")
                status = " [ISSUES: " + ", ".join(issues) + "]" if issues else " [OK]"
                print(f"  {col}: {info['dtype']} | unique={info['unique_count']}{status}")

        print(f"\n{'=' * 60}")
        print("SUMMARY OF ISSUES FOUND:")
        print(f"{'=' * 60}")

        total_issues = 0
        for name, report in full_report.items():
            dupes = report["duplicates"]["count"]
            nulls = sum(v["count"] for v in report["missing_values"].values())
            issues = dupes + nulls
            total_issues += issues
            print(f"  {name}: {dupes} duplicates + {nulls} nulls = {issues} issues")

        print(f"\nTotal issues to address: {total_issues}")

        return full_report


if __name__ == "__main__":
    import os

    base_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "raw")
    analyzer = DataQualityAnalyzer()
    report = analyzer.generate_full_report(base_path)
