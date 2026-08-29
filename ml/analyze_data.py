import pandas as pd

# Load the dataset
df = pd.read_csv("hospital_queue_data.csv")

# Show first 5 rows
print("FIRST 5 ROWS:")
print(df.head())

# Show number of rows and columns
print("\nDATASET SHAPE:")
print(df.shape)

# Show column names
print("\nCOLUMNS:")
print(df.columns)

# Check missing values
print("\nMISSING VALUES:")
print(df.isnull().sum())

# Basic statistics
print("\nSTATISTICS:")
print(df.describe())