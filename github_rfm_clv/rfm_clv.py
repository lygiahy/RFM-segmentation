"""
RFM + Customer Lifetime Value extension (portfolio version).

Builds on rfm_segmentation.py and turns the segments into CRM decisions:
which segment holds the value, what a customer in each segment is worth,
and how much a win-back campaign can spend per lapsed customer.

Steps
1. Historical value: revenue and margin per segment, and how concentrated
   revenue is.
2. Forward CLV with the retention-based formula from Marketing Analytics:
       CLV = m * (1 + d) / (1 + d - r)
   m = average monthly margin of an active customer in the segment,
   r = monthly retention rate, d = monthly discount rate.
   The dataset is too short and too cohort-based to estimate r reliably
   (lapsed customers never return in it), so r is shown as scenarios.
3. Win-back budget for Silver (lapsed but valuable customers): the most the
   business can spend per contacted customer and still break even.
4. Score spread: fixed score steps vs quintiles.

Run:  python rfm_clv.py         (needs pandas;  pip install pandas)
"""

import pandas as pd

from rfm_segmentation import INPUT_FILE, SEGMENTS, load_data, build_customer_table

# Assumptions: the data holds revenue only. Replace these with real figures.
GROSS_MARGIN = 0.30                     # share of revenue kept as profit
MONTHLY_DISCOUNT = 0.01                 # about 12.7% a year
RETENTION_SCENARIOS = [0.3, 0.5, 0.7]   # monthly retention rates to compare
WINBACK_RATES = [0.05, 0.10, 0.20]      # share of contacted Silver customers who return
OUTPUT_FILE = "segment_clv.csv"


def active_months(customer):
    """Months between first and last purchase, at least one."""
    dates = [t["date"] for t in customer["transactions"]]
    return max((max(dates) - min(dates)).days / 30, 1)


def build_table(data):
    """RFM table from the assignment plus monthly margin per customer."""
    table = pd.DataFrame(build_customer_table(data)).set_index("customer_id")
    months = {c["customer_id"]: active_months(c) for c in data["customers"]}
    table["active_months"] = pd.Series(months)
    table["margin_to_date"] = table["monetary"] * GROSS_MARGIN
    table["monthly_margin"] = table["margin_to_date"] / table["active_months"]
    return table


def clv(monthly_margin, retention, discount=MONTHLY_DISCOUNT):
    """Retention-based CLV for a customer who is active now."""
    return monthly_margin * (1 + discount) / (1 + discount - retention)


def segment_value(table):
    """Step 1 and 2: size, historical value and CLV scenarios per segment."""
    summary = table.groupby("segment").agg(
        customers=("monetary", "size"),
        revenue=("monetary", "sum"),
        avg_margin_to_date=("margin_to_date", "mean"),
        avg_monthly_margin=("monthly_margin", "mean"),
    )
    summary["share_of_customers_%"] = summary["customers"] / summary["customers"].sum() * 100
    summary["share_of_revenue_%"] = summary["revenue"] / summary["revenue"].sum() * 100
    for r in RETENTION_SCENARIOS:
        summary[f"clv_r{r}"] = clv(summary["avg_monthly_margin"], r)
    return summary.loc[[s for s in SEGMENTS if s in summary.index]].round(1)


def winback_budget(summary):
    """Step 3: break-even spend per contacted Silver customer.

    A returning customer is worth the CLV of an active customer. If a share p
    of contacted customers return, the campaign breaks even when the cost per
    contact equals p * CLV.
    """
    silver_margin = summary.loc["Silver", "avg_monthly_margin"]
    rows = []
    for p in WINBACK_RATES:
        row = {"winback_rate": p}
        for r in RETENTION_SCENARIOS:
            row[f"max_cost_r{r}"] = round(p * clv(silver_margin, r), 2)
        rows.append(row)
    return pd.DataFrame(rows).set_index("winback_rate")


def score_spread(table):
    """Step 4: customers per score under fixed steps and under quintiles.

    rank(method="first") splits tied values by row order so every quintile has
    the same size. That is enough for a spread check; final quintile scoring
    should treat ties consistently.
    """
    fixed = pd.DataFrame({
        "R": table["r_score"].value_counts(),
        "F": table["f_score"].value_counts(),
        "M": table["m_score"].value_counts(),
    }).reindex(range(1, 6)).fillna(0).astype(int)

    quintile = pd.DataFrame({
        "R": pd.qcut(table["recency"].rank(method="first"), 5, labels=[5, 4, 3, 2, 1]),
        "F": pd.qcut(table["frequency"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]),
        "M": pd.qcut(table["monetary"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]),
    }).apply(lambda col: col.value_counts()).reindex(range(1, 6))
    return fixed, quintile


def main():
    data = load_data(INPUT_FILE)
    table = build_table(data)

    summary = segment_value(table)
    print(f"1-2. Value by segment (margin {GROSS_MARGIN:.0%}, "
          f"monthly discount {MONTHLY_DISCOUNT:.0%}; clv_rX = CLV at monthly retention X)")
    print(summary.to_string(), "\n")

    print("3. Break-even cost per contacted Silver customer")
    print("   rows = share who return, columns = their monthly retention afterwards")
    print(winback_budget(summary).to_string(), "\n")

    fixed, quintile = score_spread(table)
    print("4. Customers per score, fixed steps (as in the assignment)")
    print(fixed.to_string())
    print("\n   Customers per score, quintiles")
    print(quintile.to_string())

    summary.to_csv(OUTPUT_FILE)
    print(f"\nSaved {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
