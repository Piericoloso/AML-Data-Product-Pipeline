import pandas as pd
from pathlib import Path


RAW_DATA_DIR = Path(".")
OUTPUT_DATA_DIR = Path("data/processed")

CUSTOMERS_PATH = RAW_DATA_DIR / "synthetic_customers.csv"
TRANSACTIONS_PATH = RAW_DATA_DIR / "synthetic_transactions.csv"

PROCESSED_TRANSACTIONS_PATH = OUTPUT_DATA_DIR / "processed_transactions.csv"
CUSTOMER_RISK_SUMMARY_PATH = OUTPUT_DATA_DIR / "customer_risk_summary.csv"


def load_data():
    customers = pd.read_csv(CUSTOMERS_PATH)
    transactions = pd.read_csv(TRANSACTIONS_PATH)
    return customers, transactions


def clean_transactions(transactions: pd.DataFrame) -> pd.DataFrame:
    transactions = transactions.copy()

    transactions["timestamp"] = pd.to_datetime(
        transactions["timestamp"],
        errors="coerce"
    )

    transactions["amount"] = pd.to_numeric(
        transactions["amount"],
        errors="coerce"
    )

    transactions["is_international"] = (
        transactions["is_international"]
        .astype(str)
        .str.lower()
        .map({"true": True, "false": False})
    )

    transactions["suspicious_flag"] = (
        transactions["suspicious_flag"]
        .astype(str)
        .str.lower()
        .map({"yes": True, "no": False})
    )

    transactions = transactions.dropna(
        subset=["customer_id", "transaction_id", "timestamp", "amount"]
    )

    transactions["customer_country"] = transactions["customer_country"].fillna("UNKNOWN")
    transactions["destination_country"] = transactions["destination_country"].fillna("UNKNOWN")
    transactions["merchant_category"] = transactions["merchant_category"].fillna("UNKNOWN")

    return transactions


def clean_customers(customers: pd.DataFrame) -> pd.DataFrame:
    customers = customers.copy()

    customers["date_of_birth"] = pd.to_datetime(
        customers["date_of_birth"],
        errors="coerce"
    )

    customers["customer_since"] = pd.to_datetime(
        customers["customer_since"],
        errors="coerce"
    )

    customers["risk_score"] = pd.to_numeric(
        customers["risk_score"],
        errors="coerce"
    )

    customers = customers.dropna(subset=["customer_id"])
    customers["country"] = customers["country"].fillna("UNKNOWN")
    customers["segment"] = customers["segment"].fillna("UNKNOWN")
    customers["industry"] = customers["industry"].fillna("UNKNOWN")

    return customers


def merge_data(transactions: pd.DataFrame, customers: pd.DataFrame) -> pd.DataFrame:
    return transactions.merge(
        customers,
        on="customer_id",
        how="left",
        suffixes=("_transaction", "_customer")
    )


def create_customer_risk_summary(df: pd.DataFrame) -> pd.DataFrame:
    customer_summary = (
        df.groupby("customer_id")
        .agg(
            total_txn_per_customer=("transaction_id", "count"),
            avg_amount=("amount", "mean"),
            total_amount=("amount", "sum"),
            max_amount=("amount", "max"),
            international_txn_count=("is_international", "sum"),
            suspicious_txn_count=("suspicious_flag", "sum"),
            avg_risk_score_at_transaction=("risk_score_at_transaction", "mean"),
            customer_country=("customer_country", "first"),
            segment=("segment", "first"),
            industry=("industry", "first"),
        )
        .reset_index()
    )

    latest_date = df["timestamp"].max()
    last_7_days = df[df["timestamp"] >= latest_date - pd.Timedelta(days=7)]

    txn_7d = (
        last_7_days.groupby("customer_id")
        .size()
        .reset_index(name="txn_count_7d")
    )

    customer_summary = customer_summary.merge(
        txn_7d,
        on="customer_id",
        how="left"
    )

    customer_summary["txn_count_7d"] = customer_summary["txn_count_7d"].fillna(0)

    customer_summary["high_risk_flag"] = (
        (customer_summary["avg_amount"] > 5000)
        | (customer_summary["max_amount"] > 10000)
        | (customer_summary["txn_count_7d"] > 10)
        | (customer_summary["suspicious_txn_count"] > 0)
        | (customer_summary["international_txn_count"] > 5)
    )

    return customer_summary


def main():
    OUTPUT_DATA_DIR.mkdir(parents=True, exist_ok=True)

    customers, transactions = load_data()

    clean_customers_df = clean_customers(customers)
    clean_transactions_df = clean_transactions(transactions)

    processed_transactions = merge_data(clean_transactions_df, clean_customers_df)
    customer_risk_summary = create_customer_risk_summary(processed_transactions)

    processed_transactions.to_csv(PROCESSED_TRANSACTIONS_PATH, index=False)
    customer_risk_summary.to_csv(CUSTOMER_RISK_SUMMARY_PATH, index=False)

    print("Transformation completed successfully.")
    print(f"Processed transactions saved to: {PROCESSED_TRANSACTIONS_PATH}")
    print(f"Customer risk summary saved to: {CUSTOMER_RISK_SUMMARY_PATH}")


if __name__ == "__main__":
    main()
