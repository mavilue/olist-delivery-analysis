from getpass import getpass

import pandas as pd
from sqlalchemy import URL, create_engine

files = {
    "customers": "olist_customers_dataset.csv",
    "geolocation": "olist_geolocation_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "order_payments": "olist_order_payments_dataset.csv",
    "order_reviews": "olist_order_reviews_dataset.csv",
    "orders": "olist_orders_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "category_translation": "product_category_name_translation.csv",
}

# Read zip codes as text to keep leading zeros
zip_columns = {
    "customer_zip_code_prefix": str,
    "seller_zip_code_prefix": str,
    "geolocation_zip_code_prefix": str,
}

engine = create_engine(URL.create(
    "postgresql+psycopg2",
    username="postgres",
    password=getpass("PostgreSQL password: "),
    host="localhost",
    port=5432,
    database="olist",
))

for table, file in files.items():
    df = pd.read_csv(f"data/{file}", dtype=zip_columns)
    df.to_sql(table, engine, if_exists="replace", index=False)
    print(f"{table}: {len(df)} rows")