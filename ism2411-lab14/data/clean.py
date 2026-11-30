import os
import pandas as pd

# Exercise 1: Inspect

df = pd.read_csv('data/messy_sales.csv')
df.info()
print(df.isnull().sum())
print((df.isnull().mean() * 100).round(1))  # % missing per column, to quote exact numbers

"""
DATA QUALITY ISSUES (fill in the real numbers from YOUR output above):
1. Customer ID has 362 missing values (7.5% of 4,800 rows); Region has 111 (2.3%) and Quantity Sold has 94 (2.0%).
2. Unit Price is dtype str but should be float (it contains "$" and "," characters).
3. Order Date is dtype str but should be datetime (mixed formats and junk like "TBD"), and 25 dates are missing.
4. Order ID has 31 missing values, so those orders cannot be identified.
5. Column names have capitals/spaces, which makes them awkward to type.
"""


# Exercise 2: Standardize column names

df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_')
print(df.columns.tolist())

# Exercise 3: Handle missing values

print('Shape before dropping:', df.shape)

# DROP: a row with no order_id or order_date cannot be identified or placed in
# time, and guessing either value would invent data. Dropping loses little.
df = df.dropna(subset=['order_id', 'order_date'])
print('Shape after dropping:', df.shape)

# FILL: for numeric columns with only a few gaps, the column mean keeps the row
# without moving the column's average. Columns still stored as text (e.g. unit_price
# with "$") cannot be averaged yet, so they are filled in Exercise 4 after conversion.
for col in ['unit_price', 'quantity_sold']:
    if pd.api.types.is_numeric_dtype(df[col]):
        df[col] = df[col].fillna(df[col].mean())
print(df.isnull().sum())

# Exercise 4: Fix types

# errors="coerce" turns anything unparseable into NaT instead of crashing.
# pandas picks one format from the first row, so dates typed another way and junk
# like "TBD" both become NaT. (format="mixed" would rescue the real dates if needed.)
df['order_date'] = pd.to_datetime(df['order_date'], errors='coerce')
print('Dates that became NaT:', df['order_date'].isna().sum())

# Strip "$" and "," so "$1,299.00" -> 1299.0 and "-$45.00" -> -45.0
if not pd.api.types.is_numeric_dtype(df['unit_price']):
    df['unit_price'] = (
        df['unit_price'].str.strip()
        .str.replace('$', '', regex=False)
        .str.replace(',', '', regex=False)
    )
df['unit_price'] = df['unit_price'].astype(float)

# Fill any remaining gaps now that both columns are numeric (see Exercise 3).
df['unit_price'] = df['unit_price'].fillna(df['unit_price'].mean())
df['quantity_sold'] = df['quantity_sold'].fillna(df['quantity_sold'].mean()).round()
df['quantity_sold'] = df['quantity_sold'].astype(int)

df['revenue'] = (df['unit_price'] * df['quantity_sold']).round(2)
print(df.dtypes)


# Exercise 5: Check duplicates

print('Duplicate rows:', df.duplicated().sum())
df = df.drop_duplicates()
print('Shape after de-duplicating:', df.shape)

# Exercise 6: Describe

print(df.describe())

"""
SUSPICIOUS STATISTICS (confirm against YOUR describe() output):
1. Negative minimum revenue: likely returns/refunds, which are real money that went
   back to customers, so KEEP them.
2. quantity_sold max of 9,999: a placeholder someone typed, not a real order, so DROP
   it (it would wildly inflate revenue totals and the mean).
3. Mean revenue (about $444) is far above the median (about $146): a few very large orders
   (big-ticket items or bulk buys) pull the mean up, so the median describes a typical order better.
4. Minimum quantity_sold is 0: an order for zero units may be a cancelled order or a data entry error.
"""
print('Rows with quantity_sold == 9999:', (df['quantity_sold'] == 9999).sum())
df = df[df['quantity_sold'] != 9999]
print('Shape after removing placeholders:', df.shape)

# Exercise 7: Save and reload

os.makedirs('data', exist_ok=True)
df.to_csv('data/clean_sales.csv', index=False)

check = pd.read_csv('data/clean_sales.csv')
check.info()  # order_date comes back as text: a CSV has no date type

check = pd.read_csv('data/clean_sales.csv', parse_dates=['order_date'])
check.info()  # order_date is datetime64 again; use this line in Lab 15
print(check.shape)

#Filling was the most ambiguous decision, because the mean is a guess. A missing quantity could be an unrecorded order or an order that never happened. I would want to know why values are missing and whether the missing rows share something. For the 356 missing customer IDs I would flag them instead of filling them.
#Each comment explains why, not only what. For example, I dropped the 9,999 quantities because a typed placeholder would inflate revenue, so a reader can follow my reasoning.
#Mean revenue (about $444) was far above the median (about $146), so a few large orders pull the average up. I also did not expect three 9,999 rows to create the $59,994 maximum revenue.