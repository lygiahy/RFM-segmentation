[README.md](https://github.com/user-attachments/files/36416191/README.md)
# RFM-segmentation# RFM Customer Segmentation in Python

Individual assignment for MSIN0312 Programming for Analytics (MSc Marketing Science, UCL).

The script reads a log of 12,390 transactions by 1,248 customers, scores every customer on Recency, Frequency and Monetary value, and groups them into six segments that a CRM team can act on. It uses only the Python standard library.

## How to run

```bash
python rfm_segmentation.py
```

The script expects `customer_data.json` in the same folder and writes `segment_summary_final.json`.

```json
{"analysis_date": "2025-10-31",
 "customers": [{"customer_id": "C0465",
                "transactions": [{"date": "2025-09-16", "amount": 87.2}]}]}
```

The course dataset is not included in this repository.

## Method

1. **Load and parse** the JSON file and convert every date string to a `datetime`.
2. **Compute RFM** for each customer:
   - Recency is the number of days since the last purchase.
   - Frequency is the number of transactions.
   - Monetary is total spend.
3. **Score each metric from 1 to 5** with fixed steps:
   - Recency loses one point for every 30 days.
   - Frequency gains one point for every 5 transactions.
   - Monetary gains one point for every 100 units.
4. **Assign segments.** Rules are checked from top to bottom, and the last rule catches everyone left, so no customer is unassigned.

| Segment | Rule | CRM action |
|---|---|---|
| Elites | R = 5, F ≥ 4, M ≥ 4 | Retain: loyalty perks, early access |
| Signature | R ≥ 4, F ≥ 3, M ≥ 3 | Grow towards Elites |
| Platinum | R ≥ 4, F ≥ 3 or M ≥ 3 | Cross-sell to build the weaker dimension |
| Gold | R ≥ 4, rest | Onboard new or light buyers to a second and third purchase |
| Silver | R ≤ 3, F ≥ 2, M ≥ 2 | Win back: lapsed customers who used to spend |
| Bronze | everyone else | Low-cost reminders only |

5. **Summarise** each segment by customer count, share of customers, and average recency, frequency and spend. Export the summary and the customer-level table to JSON.

## Output

| Segment | Customers | Share | Avg recency (days) | Avg frequency | Avg spend |
|---|---|---|---|---|---|
| Elites | 255 | 20.4% | 1.7 | 25.8 | 3,970 |
| Signature | 57 | 4.6% | 4.6 | 12.0 | 1,427 |
| Platinum | 183 | 14.7% | 8.1 | 5.4 | 503 |
| Gold | 4 | 0.3% | 10.0 | 3.3 | 157 |
| Silver | 370 | 29.6% | 134.9 | 8.6 | 920 |
| Bronze | 379 | 30.4% | 354.0 | 2.5 | 138 |

## Limitations

- **Fixed score steps bunch customers together.** 56% of customers get M = 5 (any spend above 400) and only 3 customers get R = 4. Quintile scores would spread customers more evenly.
- **Segments describe, they do not prove.** A segment shows who to target. Whether a campaign works has to be tested against a held-out control group.

A follow-up project, `clv-segment-value`, adds Customer Lifetime Value to these segments.
