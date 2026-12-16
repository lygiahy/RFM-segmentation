"""
RFM customer segmentation (MSIN0312 Programming for Analytics, individual assignment).

Reads customer_data.json, computes Recency, Frequency and Monetary value for
every customer, scores each metric from 1 to 5, assigns one of six segments
and exports a summary to segment_summary_final.json.

Run:  python rfm_segmentation.py
Needs only the Python standard library.
"""

import json
from datetime import datetime

INPUT_FILE = "customer_data.json"
OUTPUT_FILE = "segment_summary_final.json"
DATE_FORMAT = "%Y-%m-%d"

# Segment order is used for printing and for the exported summary.
SEGMENTS = ["Elites", "Signature", "Platinum", "Gold", "Silver", "Bronze"]


def load_data(path):
    """Load the JSON file and turn every date string into a datetime."""
    with open(path, "r", encoding="utf-8") as file:
        data = json.load(file)

    data["analysis_date"] = datetime.strptime(data["analysis_date"], DATE_FORMAT)
    for customer in data["customers"]:
        for transaction in customer["transactions"]:
            transaction["date"] = datetime.strptime(transaction["date"], DATE_FORMAT)
    return data


def print_overview(data):
    """Print number of customers, number of transactions and earliest date."""
    customers = data["customers"]
    all_dates = [t["date"] for c in customers for t in c["transactions"]]

    print("-" * 50)
    print(f"Number of customers: {len(customers)}")
    print(f"Total number of transactions: {len(all_dates)}")
    print(f"Earliest transaction date: {min(all_dates).strftime(DATE_FORMAT)}")
    print("-" * 50)


def calculate_rfm(customer, analysis_date):
    """Return recency (days), frequency (count) and monetary (total spend)."""
    transactions = customer["transactions"]
    last_purchase = max(t["date"] for t in transactions)

    recency = (analysis_date - last_purchase).days
    frequency = len(transactions)
    monetary = round(sum(t["amount"] for t in transactions), 2)
    return recency, frequency, monetary


def score_rfm(recency, frequency, monetary):
    """Score each metric from 1 (worst) to 5 (best) with fixed steps.

    Recency:   every 30 days since the last purchase removes one point.
    Frequency: every 5 transactions adds one point.
    Monetary:  every 100 units of total spend adds one point.
    """
    r_score = 5 - min(recency // 30, 4)
    f_score = 1 + min(frequency // 5, 4)
    m_score = 1 + min(int(monetary // 100), 4)
    return r_score, f_score, m_score


def assign_segment(r, f, m):
    """Map the three scores to a segment.

    The rules are checked from top to bottom and the last line catches every
    remaining customer, so no customer is left unassigned.
    """
    if r == 5 and f >= 4 and m >= 4:
        return "Elites"      # bought this month, buys often, spends the most
    if r >= 4 and f >= 3 and m >= 3:
        return "Signature"   # recent, regular and good value
    if r >= 4 and (f >= 3 or m >= 3):
        return "Platinum"    # recent and strong on frequency or spend
    if r >= 4:
        return "Gold"        # recent but still low frequency and spend (new or light buyers)
    if f >= 2 and m >= 2:
        return "Silver"      # 60+ days inactive but used to buy and spend: win-back target
    return "Bronze"          # inactive and low value


def build_customer_table(data):
    """Return one record per customer with metrics, scores and segment."""
    records = []
    for customer in data["customers"]:
        recency, frequency, monetary = calculate_rfm(customer, data["analysis_date"])
        r, f, m = score_rfm(recency, frequency, monetary)
        records.append({
            "customer_id": customer["customer_id"],
            "recency": recency,
            "frequency": frequency,
            "monetary": monetary,
            "r_score": r,
            "f_score": f,
            "m_score": m,
            "rfm_pattern": f"{r}{f}{m}",
            "segment": assign_segment(r, f, m),
        })
    return records


def summarise_segments(records):
    """Average recency, frequency and monetary value, and share, per segment."""
    total = len(records)
    summary = []
    for segment in SEGMENTS:
        members = [rec for rec in records if rec["segment"] == segment]
        if not members:
            continue
        count = len(members)
        summary.append({
            "segment": segment,
            "customer_count": count,
            "avg_recency": round(sum(r["recency"] for r in members) / count, 2),
            "avg_frequency": round(sum(r["frequency"] for r in members) / count, 2),
            "avg_monetary": round(sum(r["monetary"] for r in members) / count, 2),
            "percentage": round(count / total * 100, 2),
        })
    return summary


def print_summary(summary):
    print("Average recency, frequency and monetary value per segment:")
    print(f"{'Segment':<10}{'Count':>7}{'Share %':>9}{'Recency':>9}{'Freq':>7}{'Monetary':>10}")
    for row in summary:
        print(f"{row['segment']:<10}{row['customer_count']:>7}{row['percentage']:>9}"
              f"{row['avg_recency']:>9}{row['avg_frequency']:>7}{row['avg_monetary']:>10}")
    print("-" * 50)


def main():
    data = load_data(INPUT_FILE)
    print_overview(data)

    records = build_customer_table(data)
    summary = summarise_segments(records)
    print_summary(summary)

    output = {
        # Use the analysis date from the data, not today's date.
        "analysis_date": data["analysis_date"].strftime(DATE_FORMAT),
        "segment_summary": summary,
        "customers": records,
    }
    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(output, file, indent=4)
    print(f"Saved {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
