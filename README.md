# Olist Delivery Analysis

How much do late deliveries hurt customer reviews, and where should the company act first?

Analysis of about 100k orders from Olist, a Brazilian e-commerce marketplace, using Python, PostgreSQL and SQL.

**[View the live dashboard](https://mavilue-olist-delivery.streamlit.app/)**

![Dashboard](images/dashboard.png)

## Key findings

**Late** = delivered after the estimated date.

| Question | Answer |
|---|---|
| Q1: Do late orders receive worse review scores? | Yes. Average score is 2.27 for late orders vs 4.29 for on-time orders. |
| Q2: How many days of delay does it take for scores to drop? | Scores fall to 3.29 with 1-3 days of delay and to 2.10 with 4-7 days. |
| Q3: Which states have the highest late delivery rate? | AL has the highest rate (21.4%), but RJ is the priority: 13% of orders and 23% of late ones. |
| Q4: Do delays come from the seller or the carrier? | Mostly the carrier. Late orders spend 20 more days in transit, and in 72% of them the seller shipped on time. |
| Q5: Why does RJ have more delays than MG? | Transit is slower and less predictable: 10% of RJ orders take 24+ days in transit, vs 15+ in MG. |

## Recommendations

1. Investigate the routes and carriers serving RJ, focusing on the slowest deliveries.
2. Review the delivery estimate shown to RJ customers.
3. Prioritize orders about to pass 3 days of delay.

## Limitations

- The data shows correlation, not proof that delays cause low scores.
- The dataset does not identify the carrier or the reason for each delay.
- The dashboard averages reviews per order, while the SQL queries count each review, so scores may differ by 0.01.

## How to run

1. Download the [Olist dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) and place the CSV files in `data/`.
2. Create a PostgreSQL database named `olist`.
3. Install the dependencies and load the data:

```
pip install -r requirements.txt
python src/load_data.py
```

4. Run the queries in the `sql/` folder.

5. Export the dashboard data and run the app:

```
python src/export_dashboard_data.py
streamlit run dashboard/app.py
```