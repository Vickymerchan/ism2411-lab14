import os
import pandas as pd

# Exercise 1: Load it
df = pd.read_csv('retail_sales.csv')
print(df.head())
print(df.shape)  # expected: (5000, 6)
print(df.columns.tolist())
print(df.dtypes)

# Exercise 2: Filter by region
south = df[df['region'] == 'South']
print(len(south))
print(south.head())

# Exercise 3: Top 5 by revenue
top5 = df.sort_values('revenue', ascending=False).head(5)
print(top5)  # index values are not 0-4 because the index was not reset

# Exercise 4: Two-condition filter (& needs parentheses around each condition)
big_south = df[(df['region'] == 'South') & (df['revenue'] > 1000)]
print(len(big_south))
print(big_south.head())

# Exercise 5: A new column
df['per_unit'] = df['revenue'] / df['quantity']
print(df.head())
print(df['per_unit'].mean())

# Exercise 6: Unique values
print(df['region'].unique())
print(df['region'].value_counts())  # add dropna=False to count nulls too

# Exercise 7: Select columns
subset = df[['region', 'product', 'revenue']]
print(subset.shape)

# Exercise 8: Save
df.to_csv('explored.csv', index=False)
print(os.path.exists('data/explored.csv'))



# Boolean filter checks each row against a condition, producing True or False for every row and keeps only the rows where the answer is True
# df["revenue"] vs df[["revenue"]]: the single brackets return a Series (one column, 1-D), and the double brackets return a DataFrame (a table with one column). It matters when a later step needs a table
# Your steps live in code so you can rerun the whole analysis on new data in seconds and anyone can see exactly what you did. Excel work is manual clicks that are hard to repeat or check, and it gets slow with large datasets