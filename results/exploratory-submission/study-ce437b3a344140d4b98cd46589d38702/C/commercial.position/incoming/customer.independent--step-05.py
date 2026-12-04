import pandas as pd
import re

# Load review data
try:
    df_reviews = pd.read_csv('/data/olist_order_reviews_dataset.csv')
    df_orders = pd.read_csv('/data/olist_orders_dataset.csv')
    df_customers = pd.read_csv('/data/olist_customers_dataset.csv')

    # Filter negative reviews
    df_negative = df_reviews[df_reviews['review_score'] <= 2]

    # Extract keywords from comments
    def extract_keywords(text):
        if pd.isna(text):
            return []
        return re.findall(r'\b(?:delayed|defective|damaged|lost|wrong|bad|poor|not|issue|problem|complaint|refund|return|service|support|delivery|shipping|wait|waited|waitlist|delayed|late|slow|slowly|no|none|none of|none of the|none of the items|none of the products|none of the services|none of the support|none of the delivery|none of the shipping|none of the order|none of the product|none of the service|none of the support|none of the delivery|none of the shipping)\b', str(text).lower())

    df_negative['keywords'] = df_negative.apply(lambda row: extract_keywords(row['review_comment_message']), axis=1)
    df_negative['keywords_title'] = df_negative.apply(lambda row: extract_keywords(row['review_comment_title']), axis=1)

    # Merge with order and customer data
    df_negative = df_negative.merge(df_orders, on='order_id', how='left')
    df_negative = df_negative.merge(df_customers, on='customer_id', how='left')

    # Count keyword frequencies
    keyword_counts = df_negative.explode('keywords').value_counts().reset_index()
    keyword_counts.columns = ['keyword', 'count']
    print('\nTop keywords in negative reviews:')
    print(keyword_counts.head(10))

    # Check for order/customer patterns
    print('\nNegative reviews per customer:')
    print(df_negative['customer_id'].value_counts().head(5))
    print('\nNegative reviews per order:')
    print(df_negative['order_id'].value_counts().head(5))
except Exception as e:
    print(f'\nError engineering features: {str(e)}')