"""
Main Runner - Customer Churn & Customer Analytics
Runs the complete analysis pipeline from data generation to dashboard creation.

Usage:
    python run_analysis.py
"""

import os
import sys
import time

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)


def main():
    start = time.time()

    print("=" * 70)
    print("  CUSTOMER CHURN & CUSTOMER ANALYTICS")
    print("  Complete Analysis Pipeline")
    print("=" * 70)

    # Step 1: Generate Data
    print("\n[1/7] Generating datasets...")
    from data_generator import main as generate
    generate()

    # Step 2: Data Quality Analysis
    print("\n[2/7] Running data quality analysis...")
    from src.data_quality import DataQualityAnalyzer
    analyzer = DataQualityAnalyzer()
    raw_path = os.path.join(BASE_DIR, "data", "raw")
    analyzer.generate_full_report(raw_path)

    # Step 3: Data Cleaning & Integration
    print("\n[3/7] Cleaning and integrating data...")
    from src.data_cleaning import DataCleaner
    cleaner = DataCleaner()
    master_df = cleaner.run_full_pipeline(raw_path)

    proc_path = os.path.join(BASE_DIR, "data", "processed")
    os.makedirs(proc_path, exist_ok=True)
    master_df.to_csv(f"{proc_path}/master_dataset.csv", index=False)
    print(f"  Saved: {proc_path}/master_dataset.csv")

    # Step 4: Business Metrics
    print("\n[4/7] Calculating business metrics...")
    from src.metrics import BusinessMetrics
    metrics = BusinessMetrics(master_df)
    metrics.calculate_all()
    metrics.print_metrics()

    # Step 5: Customer Segmentation
    print("\n[5/7] Performing customer segmentation...")
    from src.segmentation import CustomerSegmentation
    seg = CustomerSegmentation(master_df)
    df_seg = seg.segment_by_behavior()
    seg.print_segment_rules()

    summary = seg.get_segment_summary()
    print("\nSegment Summary:")
    print(summary.to_string(index=False))

    df_seg.to_csv(f"{proc_path}/master_dataset_segmented.csv", index=False)
    print(f"\n  Saved: {proc_path}/master_dataset_segmented.csv")

    # Step 6: Visualizations
    print("\n[6/7] Generating visualizations...")
    from src.visualization import Visualizer
    viz = Visualizer(save_path=os.path.join(BASE_DIR, "reports"))
    os.makedirs(viz.save_path, exist_ok=True)

    viz.plot_churn_distribution(df_seg)
    viz.plot_churn_by_age(df_seg)
    viz.plot_churn_by_subscription(df_seg)
    viz.plot_churn_by_satisfaction(df_seg)
    viz.plot_churn_by_tenure(df_seg)
    viz.plot_churn_by_spending(df_seg)
    viz.plot_churn_by_tickets(df_seg)
    viz.plot_churn_by_frequency(df_seg)
    viz.plot_correlation_matrix(df_seg, [
        'churn', 'satisfaction_score', 'total_spend', 'purchase_frequency',
        'support_tickets', 'tenure_months', 'age', 'monthly_fee',
    ])
    viz.plot_segment_overview(df_seg)
    viz.plot_dashboard_charts(df_seg)
    print("  Charts saved to reports/")

    # Step 7: Dashboard
    print("\n[7/7] Creating Plotly dashboard...")
    from dashboard.churn_dashboard import main as dashboard
    dashboard()

    elapsed = time.time() - start
    print(f"\n{'=' * 70}")
    print(f"  PIPELINE COMPLETE")
    print(f"  Time elapsed: {elapsed:.1f} seconds")
    print(f"{'=' * 70}")

    print(f"\nDeliverables:")
    print(f"  data/raw/          - Raw datasets")
    print(f"  data/processed/    - Clean, integrated datasets")
    print(f"  reports/           - Charts and dashboard")
    print(f"  src/               - Analysis modules")
    print(f"  notebooks/         - Jupyter notebooks")
    print(f"  dashboard/         - Plotly dashboard script")


if __name__ == "__main__":
    main()
