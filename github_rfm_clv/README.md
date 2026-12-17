# RFM Segmentation and Customer Lifetime Value

Individual assignment for MSIN0312 Programming for Analytics (MSc Marketing Science, UCL), extended with the CLV method from the Marketing Analytics module.

The project starts from a log of 12,390 transactions by 1,248 customers. It scores every customer on Recency, Frequency and Monetary value, groups them into six segments, and then estimates what each segment is worth so a CRM team can decide where to spend its budget.

## Files

| File | What it does |
|---|---|
| `rfm_segmentation.py` | Assignment version. Standard library only. Computes R, F and M, scores each from 1 to 5, assigns a segment and writes `segment_summary_final.json`. |
| `rfm_clv.py` | Extension. Adds historical value, retention-based CLV scenarios, a win-back budget for lapsed customers, and a check of how the scores are spread. Writes `segment_clv.csv`. |

## How to run

```bash
pip install -r requirements.txt     # only pandas, needed for rfm_clv.py
python rfm_segmentation.py
python rfm_clv.py
```

Both scripts expect `customer_data.json` in the same folder:

```json
{"analysis_date": "2025-10-31",
 "customers": [{"customer_id": "C0465",
                "transactions": [{"date": "2025-09-16", "amount": 87.2}]}]}
```

The course dataset is not included in this repository.

## Method

**Scores.** Recency loses one point for every 30 days since the last purchase, Frequency gains one point for every 5 transactions, Monetary gains one point for every 100 units of spend. Each score runs from 1 to 5.

**Segments.** Rules are checked from top to bottom, and the last rule catches everyone left, so no customer is unassigned.

| Segment | Rule | CRM action |
|---|---|---|
| Elites | R = 5, F ≥ 4, M ≥ 4 | Retain: loyalty perks, early access |
| Signature | R ≥ 4, F ≥ 3, M ≥ 3 | Grow towards Elites |
| Platinum | R ≥ 4, F ≥ 3 or M ≥ 3 | Cross-sell to build the weaker dimension |
| Gold | R ≥ 4, rest | Onboard new or light buyers to a second and third purchase |
| Silver | R ≤ 3, F ≥ 2, M ≥ 2 | Win back: lapsed customers who used to spend |
| Bronze | everyone else | Low-cost reminders only |

**CLV.** For an active customer, `CLV = m × (1 + d) / (1 + d − r)`, with `m` the monthly margin, `r` the monthly retention rate and `d` the monthly discount rate. Margin (30%) and discount rate (1% a month) are assumptions, because the data holds revenue only.

## Results

| Segment | Customers | Share of customers | Share of revenue |
|---|---|---|---|
| Elites | 255 | 20.4% | 64.1% |
| Signature | 57 | 4.6% | 5.2% |
| Platinum | 183 | 14.7% | 5.8% |
| Gold | 4 | 0.3% | 0.0% |
| Silver | 370 | 29.6% | 21.5% |
| Bronze | 379 | 30.4% | 3.3% |

- Revenue is concentrated: one customer in five (Elites) brings in almost two thirds of revenue, so keeping them matters more than anything else.
- Silver is the largest pool of value that can still be recovered. These customers produced a fifth of revenue but have not bought for 135 days on average.
- Bronze is a third of the base and 3% of revenue, so it should get only low-cost contact.
- If 10% of contacted Silver customers come back and then stay at 50% monthly retention, the campaign breaks even at about 21.5 per contacted customer (`rfm_clv.py`, step 3).

## Limitations

- **Retention is not estimated from the data.** The dataset is short (Dec 2023 to Oct 2025, half of all transactions in October 2025) and cohort-based: customers who lapse never return in it. A back-test would only reproduce how the data was built, so retention is shown as scenarios. With a longer history I would estimate it per segment or fit a BG/NBD model.
- **Fixed score steps bunch customers.** 56% of customers get M = 5 (any spend above 400) and only 3 customers get R = 4. Quintile scores spread customers evenly; `rfm_clv.py` prints both.
- **Segments describe, they do not prove.** A segment shows who to target, not whether a campaign works. Before rolling out a Silver win-back, I would test it against a randomly held-out control group and judge it by the difference in repeat purchase between the two groups.

## Tools

Python (json, datetime, pandas).
