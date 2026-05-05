#!/usr/bin/env python3
"""Generate synthetic AML transaction and customer datasets."""

import csv
import datetime
import random
import uuid
from pathlib import Path

COUNTRIES = [
    "United States",
    "United Kingdom",
    "Canada",
    "Germany",
    "France",
    "Australia",
    "Brazil",
    "India",
    "Japan",
    "South Africa",
    "Mexico",
    "Netherlands",
    "Switzerland",
    "Singapore",
    "Ireland",
]

CURRENCIES = {
    "United States": "USD",
    "United Kingdom": "GBP",
    "Canada": "CAD",
    "Germany": "EUR",
    "France": "EUR",
    "Australia": "AUD",
    "Brazil": "BRL",
    "India": "INR",
    "Japan": "JPY",
    "South Africa": "ZAR",
    "Mexico": "MXN",
    "Netherlands": "EUR",
    "Switzerland": "CHF",
    "Singapore": "SGD",
    "Ireland": "EUR",
}

FIRST_NAMES = [
    "Alex", "Jordan", "Taylor", "Morgan", "Chris", "Sam", "Jamie", "Robin", "Avery", "Reese",
    "Casey", "Dana", "Elliot", "Hayden", "Quinn", "Riley", "Parker", "Skyler", "Drew", "Cameron",
]
LAST_NAMES = [
    "Brown", "Smith", "Johnson", "Lee", "Wilson", "Garcia", "Miller", "Davis", "Martinez", "Clark",
    "Lewis", "Walker", "Hall", "Young", "Allen", "King", "Wright", "Scott", "Torres", "Nguyen",
]

INDUSTRIES = [
    "Retail", "Wholesale", "Technology", "Finance", "Healthcare", "Hospitality", "Manufacturing", "Logistics",
    "Construction", "Real Estate", "Education", "Energy", "Professional Services",
]

SEGMENTS = ["Consumer", "SMB", "Corporate", "High Net Worth"]
MERCHANT_CATEGORIES = [
    "Retail", "Travel", "Restaurants", "Entertainment", "Grocery", "Healthcare", "Automotive", "Utilities",
    "E-commerce", "Telecommunications", "Real Estate", "Insurance",
]
TRANSACTION_TYPES = ["Payment", "Withdrawal", "Deposit", "Transfer", "Purchase"]
CHANNELS = ["Online", "Branch", "ATM", "Mobile", "POS"]
PAYMENT_METHODS = ["Credit Card", "Debit Card", "Wire Transfer", "ACH", "Mobile Wallet", "Cash"]

def sample_date_of_birth(min_age=18, max_age=80):
    today = datetime.date.today()
    years = random.randint(min_age, max_age)
    birth_year = today.year - years
    month = random.randint(1, 12)
    day = random.randint(1, 28)
    return datetime.date(birth_year, month, day).isoformat()


def sample_customer_since():
    today = datetime.date.today()
    days = random.randint(30, 365 * 10)
    return (today - datetime.timedelta(days=days)).isoformat()


def sample_amount(category):
    base = {
        "Retail": 45,
        "Travel": 320,
        "Restaurants": 60,
        "Entertainment": 95,
        "Grocery": 75,
        "Healthcare": 250,
        "Automotive": 400,
        "Utilities": 120,
        "E-commerce": 110,
        "Telecommunications": 90,
        "Real Estate": 1200,
        "Insurance": 450,
    }
    mean = base.get(category, 100)
    amount = random.lognormvariate(2.8, 0.8) * (mean / 20)
    return round(max(5.0, amount), 2)


def sample_timestamp(start_date, end_date):
    delta = end_date - start_date
    random_seconds = random.randint(0, int(delta.total_seconds()))
    return (start_date + datetime.timedelta(seconds=random_seconds)).isoformat(sep=" ", timespec="seconds")


def build_customers(num_customers, seed=42):
    random.seed(seed)
    customers = []
    for i in range(1, num_customers + 1):
        country = random.choice(COUNTRIES)
        customer = {
            "customer_id": f"CUST{i:06d}",
            "first_name": random.choice(FIRST_NAMES),
            "last_name": random.choice(LAST_NAMES),
            "date_of_birth": sample_date_of_birth(),
            "country": country,
            "currency": CURRENCIES[country],
            "customer_since": sample_customer_since(),
            "risk_score": random.randint(1, 100),
            "segment": random.choice(SEGMENTS),
            "industry": random.choice(INDUSTRIES),
            "preferred_channel": random.choice(CHANNELS),
        }
        customers.append(customer)
    return customers


def build_transactions(customers, num_transactions, seed=99):
    random.seed(seed)
    transactions = []
    start_date = datetime.datetime.now() - datetime.timedelta(days=730)
    end_date = datetime.datetime.now()

    for i in range(1, num_transactions + 1):
        customer = random.choice(customers)
        merchant_category = random.choice(MERCHANT_CATEGORIES)
        origin_country = customer["country"]
        is_international = random.random() < 0.15
        destination_country = random.choice(COUNTRIES) if is_international else origin_country
        amount = sample_amount(merchant_category)
        suspicious_score = 0

        if amount > 5000:
            suspicious_score += 3
        if is_international and destination_country != origin_country:
            suspicious_score += 2
        if merchant_category in ["Real Estate", "Automotive", "Insurance"] and amount > 2000:
            suspicious_score += 1

        transaction = {
            "transaction_id": f"TXN{i:08d}",
            "customer_id": customer["customer_id"],
            "timestamp": sample_timestamp(start_date, end_date),
            "amount": amount,
            "currency": customer["currency"],
            "customer_country": origin_country,
            "destination_country": destination_country,
            "merchant_category": merchant_category,
            "transaction_type": random.choice(TRANSACTION_TYPES),
            "payment_method": random.choice(PAYMENT_METHODS),
            "channel": random.choice(CHANNELS),
            "is_international": str(is_international),
            "suspicious_flag": "yes" if suspicious_score >= 3 else "no",
            "risk_score_at_transaction": min(100, customer["risk_score"] + random.randint(-10, 10)),
        }
        transactions.append(transaction)

    return transactions


def write_csv(filename, fieldnames, rows):
    path = Path(filename)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} rows to {path}")


def main():
    num_customers = 500
    num_transactions = 5000
    customers = build_customers(num_customers)
    transactions = build_transactions(customers, num_transactions)

    write_csv("synthetic_customers.csv", [
        "customer_id",
        "first_name",
        "last_name",
        "date_of_birth",
        "country",
        "currency",
        "customer_since",
        "risk_score",
        "segment",
        "industry",
        "preferred_channel",
    ], customers)

    write_csv("synthetic_transactions.csv", [
        "transaction_id",
        "customer_id",
        "timestamp",
        "amount",
        "currency",
        "customer_country",
        "destination_country",
        "merchant_category",
        "transaction_type",
        "payment_method",
        "channel",
        "is_international",
        "suspicious_flag",
        "risk_score_at_transaction",
    ], transactions)

if __name__ == "__main__":
    main()
