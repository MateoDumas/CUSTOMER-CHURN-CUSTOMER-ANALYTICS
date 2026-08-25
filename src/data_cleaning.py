"""
Data Cleaner - Customer Churn & Customer Analytics
Handles data cleaning, integration, and preparation for analysis.
"""

import pandas as pd
import numpy as np
from typing import Dict


class DataCleaner:
    """Cleans and integrates datasets for analysis."""

    def __init__(self):
        self.cleaning_log = []

    def _log(self, step: str, detail: str):
        self.cleaning_log.append({"step": step, "detail": detail})

    def clean_customers(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean customers dataset."""
        df = df.copy()
        initial_rows = len(df)

        self._log("Dedup", f"Removed {df.duplicated().sum()} duplicate rows")
        df = df.drop_duplicates()

        self._log("Invalid Ages", "Removing rows with impossible ages")
        df["age"] = pd.to_numeric(df["age"], errors="coerce")
        invalid_age = (df["age"] < 13) | (df["age"] > 100)
        df.loc[invalid_age, "age"] = np.nan
        df["age"] = df["age"].fillna(df["age"].median())

        self._log("Gender", "Standardizing gender values")
        gender_map = {
            "male": "Male", "M": "Male", "MALE": "Male",
            "female": "Female", "F": "Female", "FEMALE": "Female",
            "nb": "Non-Binary", "non-binary": "Non-Binary",
        }
        df["gender"] = df["gender"].str.strip().str.lower().map(
            lambda x: gender_map.get(x, "Unknown") if pd.notna(x) else "Unknown"
        )

        self._log("Location", "Trimming whitespace")
        df["location"] = df["location"].str.strip()

        self._log("Dates", "Standardizing date formats")
        for col in ["signup_date", "last_purchase_date"]:
            df[col] = pd.to_datetime(df[col], format="mixed", dayfirst=False)

        self._log("Spend", "Fixing negative total_spend values")
        df["total_spend"] = df["total_spend"].abs()
        df["total_spend"] = df["total_spend"].fillna(df["total_spend"].median())

        self._log("Satisfaction", "Filling missing satisfaction with median")
        df["satisfaction_score"] = df["satisfaction_score"].fillna(
            df["satisfaction_score"].median()
        )

        self._log("Tenure", "Calculating customer tenure in days")
        ref_date = pd.Timestamp("2025-12-31")
        df["tenure_days"] = (ref_date - df["signup_date"]).dt.days
        df["tenure_months"] = (df["tenure_days"] / 30.44).round(1)

        self._log("Days Since Purchase", "Calculating recency")
        df["days_since_purchase"] = (ref_date - df["last_purchase_date"]).dt.days

        self._log("Customers", f"Cleaned {initial_rows} -> {len(df)} rows")
        return df

    def clean_subscriptions(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean subscriptions dataset."""
        df = df.copy()
        initial_rows = len(df)

        self._log("Dedup Subs", f"Removed {df.duplicated().sum()} duplicate rows")
        df = df.drop_duplicates(subset=["subscription_id"], keep="first")

        self._log("Status", "Standardizing status values")
        status_map = {
            "active": "Active", "ACTIVE": "Active",
            "cancelled": "Cancelled", "CANCELLED": "Cancelled",
            "expired": "Expired", "EXPIRED": "Expired",
            "paused": "Paused", "PAUSED": "Paused",
        }
        df["status"] = df["status"].str.strip().str.lower().map(
            lambda x: status_map.get(x, "Unknown") if pd.notna(x) else "Unknown"
        )

        self._log("Fees", "Filling missing monthly_fee with median per type")
        median_fees = df.groupby("subscription_type")["monthly_fee"].median()
        for sub_type in df["subscription_type"].unique():
            mask = (df["subscription_type"] == sub_type) & df["monthly_fee"].isnull()
            df.loc[mask, "monthly_fee"] = median_fees[sub_type]

        df["start_date"] = pd.to_datetime(df["start_date"], format="mixed", dayfirst=False)

        self._log("Subscriptions", f"Cleaned {initial_rows} -> {len(df)} rows")
        return df

    def clean_transactions(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean transactions dataset."""
        df = df.copy()
        initial_rows = len(df)

        self._log("TXN Dedup", f"Removed {df.duplicated().sum()} duplicate rows")
        df = df.drop_duplicates()

        self._log("Amount", "Fixing missing and negative amounts")
        df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
        df["amount"] = df["amount"].abs()
        df["amount"] = df["amount"].fillna(df["amount"].median())

        df["transaction_date"] = pd.to_datetime(df["transaction_date"])

        self._log("Transactions", f"Cleaned {initial_rows} -> {len(df)} rows")
        return df

    def clean_support_tickets(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean support tickets dataset."""
        df = df.copy()
        initial_rows = len(df)

        self._log("TKT Dedup", f"Removed {df.duplicated().sum()} duplicate rows")
        df = df.drop_duplicates()

        self._log("Priority", "Standardizing priority values")
        priority_map = {
            "low": "Low", "high": "High",
            "medium": "Medium", "critical": "Critical",
        }
        df["priority"] = df["priority"].str.strip().str.lower().map(
            lambda x: priority_map.get(x, "Medium") if pd.notna(x) else "Medium"
        )

        self._log("Category", "Filling missing categories")
        df["category"] = df["category"].fillna("Unknown")

        df["ticket_date"] = pd.to_datetime(df["ticket_date"])

        self._log("Tickets", f"Cleaned {initial_rows} -> {len(df)} rows")
        return df

    def integrate_datasets(
        self,
        customers: pd.DataFrame,
        subscriptions: pd.DataFrame,
        transactions: pd.DataFrame,
        tickets: pd.DataFrame,
    ) -> pd.DataFrame:
        """Integrate all datasets into a master dataset."""
        print("Integrating datasets...")

        txn_agg = transactions.groupby("customer_id").agg(
            total_transactions=("transaction_id", "count"),
            avg_transaction_amount=("amount", "mean"),
            max_transaction_amount=("amount", "max"),
            min_transaction_amount=("amount", "min"),
            last_transaction_date=("transaction_date", "max"),
        ).reset_index()

        ticket_agg = tickets.groupby("customer_id").agg(
            total_tickets=("ticket_id", "count"),
            high_priority_tickets=("priority", lambda x: (x == "High").sum()),
            resolved_tickets=("status", lambda x: (x == "Resolved").sum()),
            avg_resolution_time=("resolution_time_hours", "mean"),
        ).reset_index()

        sub_agg = subscriptions.groupby("customer_id").agg(
            subscription_type=("subscription_type", "first"),
            monthly_fee=("monthly_fee", "first"),
            subscription_status=("status", "first"),
            contract_length=("contract_length", "first"),
        ).reset_index()

        master = customers.merge(sub_agg, on="customer_id", how="left")
        master = master.merge(txn_agg, on="customer_id", how="left")
        master = master.merge(ticket_agg, on="customer_id", how="left")

        master["total_transactions"] = master["total_transactions"].fillna(0)
        master["avg_transaction_amount"] = master["avg_transaction_amount"].fillna(0)
        master["total_tickets"] = master["total_tickets"].fillna(0)
        master["high_priority_tickets"] = master["high_priority_tickets"].fillna(0)
        master["resolved_tickets"] = master["resolved_tickets"].fillna(0)
        master["avg_resolution_time"] = master["avg_resolution_time"].fillna(0)

        ref_date = pd.Timestamp("2025-12-31")
        if "last_transaction_date" in master.columns:
            master["days_since_last_txn"] = (
                ref_date - pd.to_datetime(master["last_transaction_date"])
            ).dt.days
            master["days_since_last_txn"] = master["days_since_last_txn"].fillna(master["tenure_days"])

        master["ticket_resolution_rate"] = np.where(
            master["total_tickets"] > 0,
            master["resolved_tickets"] / master["total_tickets"],
            1.0,
        )

        print(f"Master dataset: {master.shape[0]} rows x {master.shape[1]} columns")
        return master

    def run_full_pipeline(self, base_path: str) -> pd.DataFrame:
        """Execute the complete cleaning and integration pipeline."""
        print("Loading raw datasets...")
        customers = pd.read_csv(f"{base_path}/customers.csv")
        subscriptions = pd.read_csv(f"{base_path}/subscriptions.csv")
        transactions = pd.read_csv(f"{base_path}/transactions.csv")
        tickets = pd.read_csv(f"{base_path}/support_tickets.csv")

        print(f"\nRaw dataset shapes:")
        print(f"  Customers: {customers.shape}")
        print(f"  Subscriptions: {subscriptions.shape}")
        print(f"  Transactions: {transactions.shape}")
        print(f"  Support Tickets: {tickets.shape}")

        print("\nCleaning datasets...")
        customers = self.clean_customers(customers)
        subscriptions = self.clean_subscriptions(subscriptions)
        transactions = self.clean_transactions(transactions)
        tickets = self.clean_support_tickets(tickets)

        print(f"\nCleaned dataset shapes:")
        print(f"  Customers: {customers.shape}")
        print(f"  Subscriptions: {subscriptions.shape}")
        print(f"  Transactions: {transactions.shape}")
        print(f"  Support Tickets: {tickets.shape}")

        master = self.integrate_datasets(customers, subscriptions, transactions, tickets)

        print(f"\n{'=' * 60}")
        print("CLEANING LOG")
        print(f"{'=' * 60}")
        for entry in self.cleaning_log:
            print(f"  [{entry['step']}] {entry['detail']}")

        return master


if __name__ == "__main__":
    import os

    base_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "raw")
    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "processed")
    os.makedirs(out_path, exist_ok=True)

    cleaner = DataCleaner()
    master = cleaner.run_full_pipeline(base_path)

    master.to_csv(f"{out_path}/master_dataset.csv", index=False)
    print(f"\nMaster dataset saved to {out_path}/master_dataset.csv")
