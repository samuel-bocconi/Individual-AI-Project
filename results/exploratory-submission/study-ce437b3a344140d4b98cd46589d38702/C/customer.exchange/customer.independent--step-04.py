import pandas as pd

# Load review data
try:
    df_reviews = pd.read_csv('/data/olist_order_reviews_dataset.csv')
    print('\nReview score distribution:')
    print(df_reviews['review_score'].value_counts())
    print('\nNegative reviews (score <= 2):', df_reviews[df_reviews['review_score'] <= 2].shape[0])
except Exception as e:
    print(f'\nError analyzing reviews: {str(e)}')