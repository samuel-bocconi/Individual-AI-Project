import pandas as pd
import os

# Analyze headers and sample data from previous step
# Assume tables of interest are 'customer_reviews', 'products', 'customers'

# Check for 'customer_reviews' table
try:
    df_reviews = pd.read_csv('/data/customer_reviews.csv')
    print(f"customer_reviews\nHeaders: {list(df_reviews.columns)}\nRows: {len(df_reviews)}\nSample data: {df_reviews.head().to_dict()}\n")
except Exception as e:
    print(f"Error loading customer_reviews: {str(e)}\n")

# Check for 'products' table
try:
    df_products = pd.read_csv('/data/products.csv')
    print(f"products\nHeaders: {list(df_products.columns)}\nRows: {len(df_products)}\nSample data: {df_products.head().3}.to_dict()}\n")
except Exception as e:
    print(f"Error loading products: {str(e)}\n")

# Check for 'customers' table
try:
    df_customers = pd.read_csv('/data/customers.csv')
    print(f"customers\nHeaders: {list(df_customers.columns)}\nRows: {len(df_customers)}\nSample data: {df_customers.head().to_dict()}\n")
except Exception as e:
    print(f"Error loading customers: {str(e)}\n")