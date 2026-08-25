"""
Data Generator - Customer Churn & Customer Analytics
Generates realistic datasets with intentional data quality issues.
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import os
import random

np.random.seed(42)
random.seed(42)


def generate_customers(n=2500):
    """Generate customers.csv with realistic data and quality issues."""
    customer_ids = [f"CUST-{str(i).zfill(5)}" for i in range(1, n + 1)]

    ages = np.concatenate([
        np.random.normal(35, 10, int(n * 0.6)).astype(int),
        np.random.normal(55, 8, int(n * 0.25)).astype(int),
        np.random.normal(22, 3, int(n * 0.15)).astype(int),
    ])
    ages = np.clip(ages, 18, 80)[:n]

    genders = np.random.choice(
        ["Male", "Female", "Non-Binary", "male", "FEMALE", "M", "F", "nb", ""],
        size=n,
        p=[0.30, 0.30, 0.05, 0.08, 0.08, 0.05, 0.05, 0.04, 0.05],
    )

    locations = np.random.choice(
        [
            "New York", "Los Angeles", "Chicago", "Houston", "Phoenix",
            "Philadelphia", "San Antonio", "San Diego", "Dallas", "Austin",
            "Seattle", "Denver", "Boston", "Nashville", "Portland",
        ],
        size=n,
    )

    signup_start = datetime(2022, 1, 1)
    signup_dates = [
        signup_start + timedelta(days=int(d))
        for d in np.random.exponential(scale=365, size=n)
    ]
    signup_dates = [min(d, datetime(2025, 12, 31)) for d in signup_dates]

    last_purchase_days = np.random.exponential(scale=120, size=n).astype(int)
    last_purchase_dates = [
        datetime(2025, 12, 31) - timedelta(days=int(d)) for d in last_purchase_days
    ]

    purchase_frequency = np.random.poisson(lam=8, size=n)
    purchase_frequency = np.clip(purchase_frequency, 0, 50)

    total_spend = purchase_frequency * np.random.lognormal(
        mean=3.5, sigma=0.8, size=n
    )
    total_spend = np.round(total_spend, 2)

    support_tickets = np.random.poisson(lam=2, size=n)
    support_tickets = np.clip(support_tickets, 0, 15)

    satisfaction = np.random.beta(a=5, b=2, size=n) * 10
    satisfaction = np.round(satisfaction, 1)
    satisfaction = np.clip(satisfaction, 1, 10)

    churn_probability = (
        0.3
        - 0.02 * (satisfaction - 5)
        + 0.01 * support_tickets
        - 0.005 * purchase_frequency
        + 0.001 * (50 - ages)
    )
    churn_probability = np.clip(churn_probability, 0.05, 0.95)
    churn = np.random.binomial(1, churn_probability)

    df = pd.DataFrame({
        "customer_id": customer_ids,
        "age": ages,
        "gender": genders,
        "location": locations,
        "signup_date": [d.strftime("%Y-%m-%d") for d in signup_dates],
        "last_purchase_date": [d.strftime("%Y-%m-%d") for d in last_purchase_dates],
        "purchase_frequency": purchase_frequency,
        "total_spend": total_spend,
        "support_tickets": support_tickets,
        "satisfaction_score": satisfaction,
        "churn": churn,
    })

    # Introduce data quality issues
    # Missing values
    missing_indices = np.random.choice(n, size=int(n * 0.03), replace=False)
    df.loc[missing_indices, "age"] = np.nan

    missing_gender = np.random.choice(n, size=int(n * 0.02), replace=False)
    df.loc[missing_gender, "gender"] = np.nan

    missing_satisfaction = np.random.choice(n, size=int(n * 0.04), replace=False)
    df.loc[missing_satisfaction, "satisfaction_score"] = np.nan

    # Duplicate rows
    duplicates = df.sample(n=15, random_state=42)
    df = pd.concat([df, duplicates], ignore_index=True)

    # Invalid values
    invalid_age_idx = np.random.choice(df.index, size=5, replace=False)
    df.loc[invalid_age_idx, "age"] = np.random.choice([-5, 200, 0, 150, -10])

    invalid_spend_idx = np.random.choice(df.index, size=8, replace=False)
    df.loc[invalid_spend_idx, "total_spend"] = np.random.choice([-100, -50, 0, -200])

    # Date format inconsistencies
    date_inconsist_idx = np.random.choice(df.index, size=10, replace=False)
    for idx in date_inconsist_idx[:5]:
        if pd.notna(df.loc[idx, "signup_date"]):
            d = pd.to_datetime(df.loc[idx, "signup_date"])
            df.loc[idx, "signup_date"] = d.strftime("%d/%m/%Y")
    for idx in date_inconsist_idx[5:]:
        if pd.notna(df.loc[idx, "last_purchase_date"]):
            d = pd.to_datetime(df.loc[idx, "last_purchase_date"])
            df.loc[idx, "last_purchase_date"] = d.strftime("%d/%m/%Y")

    # White space in strings
    whitespace_idx = np.random.choice(df.index, size=8, replace=False)
    for idx in whitespace_idx:
        df.loc[idx, "location"] = "  " + str(df.loc[idx, "location"]) + "  "

    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    return df


def generate_subscriptions(customers_df, n=None):
    """Generate subscriptions.csv linked to customers."""
    if n is None:
        n = len(customers_df)

    customer_ids = customers_df["customer_id"].tolist()

    subscription_types = np.random.choice(
        ["Basic", "Standard", "Premium", "Enterprise"],
        size=n,
        p=[0.35, 0.30, 0.25, 0.10],
    )

    monthly_fees = []
    for st in subscription_types:
        if st == "Basic":
            monthly_fees.append(round(np.random.uniform(9.99, 19.99), 2))
        elif st == "Standard":
            monthly_fees.append(round(np.random.uniform(29.99, 49.99), 2))
        elif st == "Premium":
            monthly_fees.append(round(np.random.uniform(59.99, 99.99), 2))
        else:
            monthly_fees.append(round(np.random.uniform(149.99, 299.99), 2))

    status = np.where(
        customers_df["churn"].values == 1,
        np.random.choice(["Cancelled", "Expired"], size=n, p=[0.7, 0.3]),
        np.random.choice(["Active", "Paused"], size=n, p=[0.85, 0.15]),
    )

    subscription_start = customers_df["signup_date"].values

    contract_length = np.random.choice(
        ["Monthly", "Quarterly", "Annual"], size=n, p=[0.45, 0.30, 0.25]
    )

    df = pd.DataFrame({
        "subscription_id": [f"SUB-{str(i).zfill(6)}" for i in range(1, n + 1)],
        "customer_id": customer_ids,
        "subscription_type": subscription_types,
        "monthly_fee": monthly_fees,
        "status": status,
        "contract_length": contract_length,
        "start_date": subscription_start,
    })

    # Data quality issues
    # Missing values
    missing_fee = np.random.choice(n, size=int(n * 0.02), replace=False)
    df.loc[missing_fee, "monthly_fee"] = np.nan

    # Inconsistent status values
    inconsistent_status = np.random.choice(n, size=20, replace=False)
    status_variants = ["active", "ACTIVE", "Active", "cancelled", "CANCELLED"]
    for idx in inconsistent_status:
        df.loc[idx, "status"] = np.random.choice(status_variants)

    # Duplicate subscription IDs
    dup_ids = np.random.choice(df["subscription_id"], size=10, replace=False)
    for did in dup_ids:
        mask = df["subscription_id"] == did
        if mask.sum() > 0:
            df.loc[mask, "monthly_fee"] = df.loc[mask, "monthly_fee"].iloc[0]

    return df


def generate_transactions(customers_df, n_transactions=15000):
    """Generate transactions.csv."""
    customer_ids = customers_df["customer_id"].tolist()

    chosen_customers = np.random.choice(customer_ids, size=n_transactions, replace=True)

    amounts = np.random.lognormal(mean=3.5, sigma=1.0, size=n_transactions)
    amounts = np.round(amounts, 2)

    transaction_dates = [
        datetime(2023, 1, 1) + timedelta(days=int(d))
        for d in np.random.exponential(scale=200, size=n_transactions)
    ]
    transaction_dates = [min(d, datetime(2025, 12, 31)) for d in transaction_dates]

    product_categories = np.random.choice(
        [
            "Subscription Renewal",
            "Add-on Service",
            "Premium Feature",
            "Support Package",
            "Training",
            "Upgrade",
        ],
        size=n_transactions,
        p=[0.40, 0.20, 0.15, 0.10, 0.08, 0.07],
    )

    payment_methods = np.random.choice(
        ["Credit Card", "Debit Card", "PayPal", "Bank Transfer", "Crypto"],
        size=n_transactions,
        p=[0.40, 0.25, 0.20, 0.10, 0.05],
    )

    df = pd.DataFrame({
        "transaction_id": [f"TXN-{str(i).zfill(7)}" for i in range(1, n_transactions + 1)],
        "customer_id": chosen_customers,
        "amount": amounts,
        "transaction_date": [d.strftime("%Y-%m-%d") for d in transaction_dates],
        "product_category": product_categories,
        "payment_method": payment_methods,
    })

    # Data quality issues
    missing_amount = np.random.choice(n_transactions, size=int(n_transactions * 0.01), replace=False)
    df.loc[missing_amount, "amount"] = np.nan

    negative_amounts = np.random.choice(df.index, size=12, replace=False)
    df.loc[negative_amounts, "amount"] = -np.abs(df.loc[negative_amounts, "amount"])

    return df


def generate_support_tickets(customers_df, n_tickets=8000):
    """Generate support_tickets.csv."""
    customer_ids = customers_df["customer_id"].tolist()
    chosen_customers = np.random.choice(customer_ids, size=n_tickets, replace=True)

    ticket_dates = [
        datetime(2023, 1, 1) + timedelta(days=int(d))
        for d in np.random.exponential(scale=180, size=n_tickets)
    ]
    ticket_dates = [min(d, datetime(2025, 12, 31)) for d in ticket_dates]

    categories = np.random.choice(
        [
            "Billing Issue",
            "Technical Problem",
            "Account Access",
            "Feature Request",
            "Cancellation Request",
            "General Inquiry",
            "Service Outage",
            "Data Issue",
        ],
        size=n_tickets,
        p=[0.20, 0.25, 0.15, 0.10, 0.10, 0.10, 0.05, 0.05],
    )

    priorities = np.random.choice(
        ["Low", "Medium", "High", "Critical"],
        size=n_tickets,
        p=[0.30, 0.40, 0.20, 0.10],
    )

    statuses = np.random.choice(
        ["Open", "In Progress", "Resolved", "Closed", "Pending"],
        size=n_tickets,
        p=[0.05, 0.10, 0.50, 0.25, 0.10],
    )

    resolution_times = np.random.exponential(scale=48, size=n_tickets).astype(int)
    resolution_times = np.clip(resolution_times, 0, 720)

    df = pd.DataFrame({
        "ticket_id": [f"TKT-{str(i).zfill(6)}" for i in range(1, n_tickets + 1)],
        "customer_id": chosen_customers,
        "ticket_date": [d.strftime("%Y-%m-%d") for d in ticket_dates],
        "category": categories,
        "priority": priorities,
        "status": statuses,
        "resolution_time_hours": resolution_times,
    })

    # Data quality issues
    missing_category = np.random.choice(n_tickets, size=int(n_tickets * 0.03), replace=False)
    df.loc[missing_category, "category"] = np.nan

    inconsistent_priority = np.random.choice(n_tickets, size=25, replace=False)
    priority_variants = ["high", "HIGH", "Low", "low", "medium", "MEDIUM"]
    for idx in inconsistent_priority:
        df.loc[idx, "priority"] = np.random.choice(priority_variants)

    return df


def main():
    """Generate all datasets and save to data/raw/."""
    base_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "raw")
    os.makedirs(base_path, exist_ok=True)

    print("Generating customers dataset...")
    customers = generate_customers(n=2500)
    customers.to_csv(os.path.join(base_path, "customers.csv"), index=False)
    print(f"  -> {len(customers)} rows saved to customers.csv")

    print("Generating subscriptions dataset...")
    subscriptions = generate_subscriptions(customers)
    subscriptions.to_csv(os.path.join(base_path, "subscriptions.csv"), index=False)
    print(f"  -> {len(subscriptions)} rows saved to subscriptions.csv")

    print("Generating transactions dataset...")
    transactions = generate_transactions(customers, n_transactions=15000)
    transactions.to_csv(os.path.join(base_path, "transactions.csv"), index=False)
    print(f"  -> {len(transactions)} rows saved to transactions.csv")

    print("Generating support tickets dataset...")
    tickets = generate_support_tickets(customers, n_tickets=8000)
    tickets.to_csv(os.path.join(base_path, "support_tickets.csv"), index=False)
    print(f"  -> {len(tickets)} rows saved to support_tickets.csv")

    print("\nAll datasets generated successfully!")
    print(f"Files saved to: {base_path}")


if __name__ == "__main__":
    main()
