import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import sqlite3
import os

file_name = "cleaned_dataset.csv"

# Check if file exists
if not os.path.exists(file_name):
    print("File not found. Make sure cleaned_dataset.csv is in the same folder.")
    exit()

# Load dataset safely
try:
    df = pd.read_csv(file_name, encoding="latin1")
    print("Dataset loaded successfully")
except Exception as e:
    print("Error loading dataset:", e)
    exit()

print("Dataset Shape:", df.shape)
print("Columns:", df.columns.tolist())

# Convert Transaction_Date to datetime if exists
if "Transaction_Date" in df.columns:
    df["Transaction_Date"] = pd.to_datetime(df["Transaction_Date"], errors="coerce")

# Descriptive Statistics
print("\nNumerical Summary:")
print(df.describe())

print("\nCategorical Summary:")
print(df.describe(include="object"))

# Histogram for Amount
if "Amount" in df.columns:
    plt.figure()
    df["Amount"].hist(bins=20)
    plt.title("Distribution of Amount")
    plt.xlabel("Amount")
    plt.ylabel("Frequency")
    plt.show()

# Bar chart for Product Category
if "Product_Category" in df.columns:
    plt.figure()
    df["Product_Category"].value_counts().plot(kind="bar")
    plt.title("Product Category Distribution")
    plt.xlabel("Category")
    plt.ylabel("Count")
    plt.show()

# SQL Analysis using SQLite
conn = sqlite3.connect(":memory:")
df.to_sql("sales", conn, index=False, if_exists="replace")

# Top 5 Categories by Revenue
if "Amount" in df.columns and "Product_Category" in df.columns:
    query1 = """
    SELECT Product_Category,
           SUM(Amount) AS Total_Revenue
    FROM sales
    GROUP BY Product_Category
    ORDER BY Total_Revenue DESC
    LIMIT 5;
    """
    result1 = pd.read_sql_query(query1, conn)
    print("\nTop 5 Categories by Revenue:")
    print(result1)

# Monthly Revenue Trend
if "Transaction_Date" in df.columns and "Amount" in df.columns:
    query2 = """
    SELECT strftime('%Y-%m', Transaction_Date) AS Month,
           SUM(Amount) AS Monthly_Revenue
    FROM sales
    WHERE Transaction_Date IS NOT NULL
    GROUP BY Month
    ORDER BY Month;
    """
    result2 = pd.read_sql_query(query2, conn)
    print("\nMonthly Revenue Trend:")
    print(result2)

# Scatter Plot: Customer Age vs Amount
if "Customer_Age" in df.columns and "Amount" in df.columns:
    plt.figure()
    plt.scatter(df["Customer_Age"], df["Amount"])
    plt.title("Customer Age vs Amount")
    plt.xlabel("Customer Age")
    plt.ylabel("Amount")
    plt.show()

# Correlation Heatmap
numeric_df = df.select_dtypes(include=np.number)
if not numeric_df.empty:
    plt.figure()
    sns.heatmap(numeric_df.corr(), annot=True)
    plt.title("Correlation Heatmap")
    plt.show()

# KPI Summary
if "Amount" in df.columns:
    print("\nKPI Summary")
    print("Total Revenue:", df["Amount"].sum())
    print("Average Transaction Value:", df["Amount"].mean())
    print("Total Transactions:", len(df))

conn.close()

print("\nEDA completed successfully")