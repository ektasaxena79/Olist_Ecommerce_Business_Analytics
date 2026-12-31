# ==========================================
# E-COMMERCE SALES & BUSINESS ANALYTICS
# Python Data Analysis
# ==========================================

import sqlite3
import pandas as pd

# 1. Connect to SQLite database
database_path = r"C:\Users\Hp\OneDrive\Desktop\E_Commerce_SQL_Analytics.db"

conn = sqlite3.connect(database_path)

print("=" * 50)
print("DATABASE CONNECTED SUCCESSFULLY!")
print("=" * 50)

# 2. Load Olist orders dataset
df = pd.read_sql_query(
    "SELECT * FROM olist_orders_dataset",
    conn
)

# 3. Dataset dimensions
print("\n1. DATASET SIZE")
print("Total Rows:", df.shape[0])
print("Total Columns:", df.shape[1])

# 4. Display column names
print("\n2. COLUMN NAMES")
print(df.columns.tolist())

# 5. Dataset information
print("\n3. DATASET INFORMATION")
df.info()

# 6. Check missing values
print("\n4. MISSING VALUES")
missing_values = df.isnull().sum()
print(missing_values)

print("\nTotal Missing Values:", df.isnull().sum().sum())

# 7. Check duplicate records
print("\n5. DUPLICATE RECORDS")
duplicate_count = df.duplicated().sum()
print("Total Duplicate Rows:", duplicate_count)

# 8. Statistical summary
print("\n6. STATISTICAL SUMMARY")
print(df.describe(include="all"))

# 9. DATA CLEANING

print("\n7. DATA CLEANING")

# Convert date columns into datetime format
date_columns = [
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "order_estimated_delivery_date"
]

for column in date_columns:
    df[column] = pd.to_datetime(df[column], errors="coerce")

print("Date columns converted successfully!")

# Remove duplicate records
df = df.drop_duplicates()

print("Duplicate records removed:", df.duplicated().sum())

# Check missing values after cleaning
print("\nMissing values after cleaning:")
print(df.isnull().sum())

# Save cleaned dataset
df.to_csv("cleaned_orders.csv", index=False)

print("\nCleaned dataset saved successfully!")

# 10. ORDER STATUS ANALYSIS

print("\n8. ORDER STATUS ANALYSIS")

order_status = df["order_status"].value_counts()

print(order_status)

print("\nOrder Status Percentage:")

status_percentage = (
    df["order_status"].value_counts(normalize=True) * 100
)

print(status_percentage.round(2))

# 11. MONTHLY ORDER TREND ANALYSIS


df["order_month"] = df["order_purchase_timestamp"].dt.to_period("M")

monthly_orders = (
    df.groupby("order_month")
    .size()
    .reset_index(name="total_orders")
)

print("\n9. MONTHLY ORDER TREND")
print(monthly_orders.to_string(index=False))

# 12. MONTHLY REVENUE ANALYSIS

print("\n10. MONTHLY REVENUE ANALYSIS")

payments = pd.read_sql_query(
    "SELECT order_id, payment_value FROM olist_order_payments_dataset",
    conn
)

orders = pd.read_sql_query(
    "SELECT order_id, order_purchase_timestamp, order_status FROM olist_orders_dataset",
    conn
)

orders["order_purchase_timestamp"] = pd.to_datetime(
    orders["order_purchase_timestamp"]
)

# Consider delivered orders only
delivered_orders = orders[
    orders["order_status"] == "delivered"
]

# Combine orders and payments
revenue_data = delivered_orders.merge(
    payments,
    on="order_id",
    how="inner"
)

# Calculate monthly revenue
revenue_data["month"] = (
    revenue_data["order_purchase_timestamp"].dt.to_period("M")
)

monthly_revenue = (
    revenue_data.groupby("month")["payment_value"]
    .sum()
    .reset_index()
)

monthly_revenue.columns = ["Month", "Revenue"]

print(monthly_revenue.to_string(index=False))

# Save monthly revenue report
monthly_revenue.to_csv("monthly_revenue.csv", index=False)

print("\nMonthly revenue report saved successfully!")

# 13. MONTHLY REVENUE VISUALIZATION

import matplotlib.pyplot as plt

plt.figure(figsize=(12, 6))

plt.plot(
    monthly_revenue["Month"].astype(str),
    monthly_revenue["Revenue"],
    marker="o"
)

plt.title("Monthly E-Commerce Revenue Trend")
plt.xlabel("Month")
plt.ylabel("Revenue (Brazilian Real)")
plt.xticks(rotation=45)
plt.grid(True)

plt.tight_layout()

plt.savefig("monthly_revenue_chart.png")

plt.show()

print("Revenue chart saved successfully!")

# 14. PAYMENT METHOD ANALYSIS

print("\n11. PAYMENT METHOD ANALYSIS")

payment_methods = pd.read_sql_query(
    """
    SELECT
        payment_type,
        COUNT(*) AS total_transactions,
        ROUND(SUM(payment_value), 2) AS total_revenue
    FROM olist_order_payments_dataset
    GROUP BY payment_type
    ORDER BY total_transactions DESC
    """,
    conn
)

print(payment_methods.to_string(index=False))

# Save payment analysis
payment_methods.to_csv("payment_method_analysis.csv", index=False)

print("\nPayment method report saved successfully!")

# 15. CUSTOMER STATE ANALYSIS

print("\n12. CUSTOMER STATE ANALYSIS")

state_analysis = pd.read_sql_query(
    """
    SELECT
        c.customer_state,
        COUNT(DISTINCT o.order_id) AS total_orders
    FROM olist_customers_dataset c
    JOIN olist_orders_dataset o
        ON c.customer_id = o.customer_id
    GROUP BY c.customer_state
    ORDER BY total_orders DESC
    """,
    conn
)

print(state_analysis.to_string(index=False))

# Save state analysis
state_analysis.to_csv("customer_state_analysis.csv", index=False)

print("\nCustomer state report saved successfully!")

# 16. DELIVERY TIME ANALYSIS

print("\n13. DELIVERY TIME ANALYSIS")

# Select delivered orders
delivered = df[
    (df["order_status"] == "delivered") &
    (df["order_delivered_customer_date"].notna()) &
    (df["order_purchase_timestamp"].notna())
].copy()

# Calculate delivery time in days
delivered["delivery_days"] = (
    delivered["order_delivered_customer_date"] -
    delivered["order_purchase_timestamp"]
).dt.total_seconds() / 86400

# Calculate average and median delivery time
average_delivery = delivered["delivery_days"].mean()
median_delivery = delivered["delivery_days"].median()

print("Total Delivered Orders:", len(delivered))
print("Average Delivery Time:", round(average_delivery, 2), "days")
print("Median Delivery Time:", round(median_delivery, 2), "days")

# Save delivery analysis
delivered[["order_id", "delivery_days"]].to_csv(
    "delivery_time_analysis.csv",
    index=False
)

print("\nDelivery analysis saved successfully!")

# 17. ON-TIME VS LATE DELIVERY ANALYSIS

print("\n14. DELIVERY PERFORMANCE ANALYSIS")

delivery_data = df[
    (df["order_status"] == "delivered") &
    (df["order_delivered_customer_date"].notna()) &
    (df["order_estimated_delivery_date"].notna())
].copy()

# Compare actual and estimated delivery dates
delivery_data["delivery_status"] = (
    delivery_data["order_delivered_customer_date"] <=
    delivery_data["order_estimated_delivery_date"]
).map({
    True: "On Time",
    False: "Late"
})

# Count delivery performance
delivery_summary = (
    delivery_data["delivery_status"]
    .value_counts()
    .reset_index()
)

delivery_summary.columns = ["Delivery Status", "Total Orders"]

print(delivery_summary.to_string(index=False))

# Calculate percentages
print("\nDelivery Percentages:")
print(
    (delivery_data["delivery_status"].value_counts(normalize=True) * 100)
    .round(2)
)

# Save report
delivery_summary.to_csv(
    "delivery_performance.csv",
    index=False
)

print("\nDelivery performance report saved successfully!")

# 18. CUSTOMER REVIEW ANALYSIS

print("\n15. CUSTOMER REVIEW ANALYSIS")

review_data = pd.read_sql_query(
    """
    SELECT
        review_score,
        COUNT(*) AS total_reviews
    FROM olist_order_reviews_dataset
    GROUP BY review_score
    ORDER BY review_score
    """,
    conn
)

print(review_data.to_string(index=False))

# Calculate average review score
average_review = pd.read_sql_query(
    """
    SELECT ROUND(AVG(review_score), 2) AS average_rating
    FROM olist_order_reviews_dataset
    """,
    conn
)

print("\nAverage Customer Rating:")
print(average_review)

# Save review analysis
review_data.to_csv("customer_review_analysis.csv", index=False)

print("\nCustomer review report saved successfully!")

# 19. PRODUCT CATEGORY REVENUE ANALYSIS

print("\n16. PRODUCT CATEGORY REVENUE ANALYSIS")

category_revenue = pd.read_sql_query(
    """
    SELECT
        COALESCE(t.product_category_name_english,
                 p.product_category_name,
                 'Unknown') AS product_category,
        ROUND(SUM(oi.price), 2) AS total_revenue,
        COUNT(*) AS total_items_sold
    FROM olist_order_items_dataset oi
    JOIN olist_products_dataset p
        ON oi.product_id = p.product_id
    LEFT JOIN product_category_name_translation t
        ON p.product_category_name = t.product_category_name
    GROUP BY product_category
    ORDER BY total_revenue DESC
    LIMIT 10
    """,
    conn
)

print(category_revenue.to_string(index=False))

# Save category report
category_revenue.to_csv(
    "product_category_revenue.csv",
    index=False
)

print("\nProduct category report saved successfully!")

# 20. TOP 10 SELLER PERFORMANCE ANALYSIS

print("\n17. TOP 10 SELLER PERFORMANCE")

seller_analysis = pd.read_sql_query(
    """
    SELECT
        seller_id,
        COUNT(DISTINCT order_id) AS total_orders,
        COUNT(*) AS total_items_sold,
        ROUND(SUM(price), 2) AS total_revenue
    FROM olist_order_items_dataset
    GROUP BY seller_id
    ORDER BY total_revenue DESC
    LIMIT 10
    """,
    conn
)

print(seller_analysis.to_string(index=False))

# Save seller report
seller_analysis.to_csv(
    "top_10_seller_analysis.csv",
    index=False
)

print("\nSeller analysis report saved successfully!")

# 21. PAYMENT METHOD VISUALIZATION

print("\n18. PAYMENT METHOD VISUALIZATION")

plt.figure(figsize=(10, 6))

plt.bar(
    payment_methods["payment_type"],
    payment_methods["total_transactions"]
)

plt.title("Transactions by Payment Method")
plt.xlabel("Payment Method")
plt.ylabel("Number of Transactions")
plt.xticks(rotation=30)
plt.grid(axis="y", alpha=0.3)

plt.tight_layout()

plt.savefig("payment_method_chart.png")
plt.show()

print("Payment method chart saved successfully!")

# 22. CUSTOMER REVIEW VISUALIZATION

print("\n19. CUSTOMER REVIEW VISUALIZATION")

plt.figure(figsize=(9, 5))

plt.bar(
    review_data["review_score"].astype(str),
    review_data["total_reviews"]
)

plt.title("Customer Review Score Distribution")
plt.xlabel("Review Score (1 to 5 Stars)")
plt.ylabel("Number of Reviews")
plt.grid(axis="y", alpha=0.3)

plt.tight_layout()

plt.savefig("customer_review_chart.png")
plt.show()

print("Customer review chart saved successfully!")

# ==========================================
# 24. PRODUCT CATEGORY REVENUE VISUALIZATION
# ==========================================

print("\n20. PRODUCT CATEGORY REVENUE CHART")

plt.figure(figsize=(12, 7))

plt.barh(
    category_revenue["product_category"].astype(str)[::-1],
    category_revenue["total_revenue"][::-1]
)

plt.title("Top 10 Product Categories by Revenue")
plt.xlabel("Revenue (Brazilian Real)")
plt.ylabel("Product Category")
plt.tight_layout()

plt.savefig("product_category_revenue_chart.png")
plt.show()


# ==========================================
# 25. TOP SELLER REVENUE VISUALIZATION
# ==========================================

print("\n21. TOP SELLER REVENUE CHART")

plt.figure(figsize=(12, 6))

plt.bar(
    seller_analysis["seller_id"].astype(str),
    seller_analysis["total_revenue"]
)

plt.title("Top 10 Sellers by Revenue")
plt.xlabel("Seller ID")
plt.ylabel("Revenue (Brazilian Real)")
plt.xticks(rotation=45)

plt.tight_layout()

plt.savefig("top_sellers_chart.png")
plt.show()


# ==========================================
# 26. CUSTOMER STATE VISUALIZATION
# ==========================================

print("\n22. CUSTOMER STATE CHART")

plt.figure(figsize=(12, 6))

plt.bar(
    state_analysis["customer_state"],
    state_analysis["total_orders"]
)

plt.title("Orders by Brazilian State")
plt.xlabel("Customer State")
plt.ylabel("Total Orders")
plt.xticks(rotation=45)

plt.tight_layout()

plt.savefig("customer_state_chart.png")
plt.show()


# ==========================================
# 27. DELIVERY PERFORMANCE VISUALIZATION
# ==========================================

print("\n23. DELIVERY PERFORMANCE CHART")

plt.figure(figsize=(8, 6))

plt.pie(
    delivery_summary["Total Orders"],
    labels=delivery_summary["Delivery Status"],
    autopct="%1.1f%%",
    startangle=90
)

plt.title("On-Time vs Late Deliveries")
plt.tight_layout()

plt.savefig("delivery_performance_chart.png")
plt.show()


# ==========================================
# 28. BUSINESS PERFORMANCE SUMMARY
# ==========================================

print("\n24. BUSINESS PERFORMANCE SUMMARY")

total_orders = len(df)

delivered_orders_count = (
    df["order_status"] == "delivered"
).sum()

average_order_value = pd.read_sql_query(
    """
    SELECT ROUND(
        SUM(payment_value) * 1.0 /
        COUNT(DISTINCT order_id), 2
    ) AS average_order_value
    FROM olist_order_payments_dataset
    """,
    conn
)["average_order_value"].iloc[0]

total_revenue = pd.read_sql_query(
    """
    SELECT ROUND(SUM(payment_value), 2) AS total_revenue
    FROM olist_order_payments_dataset
    """,
    conn
)["total_revenue"].iloc[0]

average_customer_rating = average_review[
    "average_rating"
].iloc[0]

summary = pd.DataFrame({
    "Business Metric": [
        "Total Orders",
        "Delivered Orders",
        "Total Payment Revenue",
        "Average Order Value",
        "Average Customer Rating"
    ],
    "Value": [
        total_orders,
        delivered_orders_count,
        total_revenue,
        average_order_value,
        average_customer_rating
    ]
})

print(summary.to_string(index=False))

summary.to_csv("business_performance_summary.csv", index=False)


# ==========================================
# 29. SAVE FINAL ANALYSIS REPORTS
# ==========================================

print("\n25. FINAL REPORT EXPORT")

# Export monthly orders
monthly_orders.to_csv(
    "monthly_orders.csv",
    index=False
)

# Export cleaned orders
df.to_csv(
    "cleaned_orders.csv",
    index=False
)

# Export all major analysis results
category_revenue.to_csv(
    "category_revenue_report.csv",
    index=False
)

seller_analysis.to_csv(
    "seller_performance_report.csv",
    index=False
)

state_analysis.to_csv(
    "state_performance_report.csv",
    index=False
)

delivery_summary.to_csv(
    "delivery_summary_report.csv",
    index=False
)

print("\nAll reports exported successfully!")


# ==========================================
# 30. PROJECT COMPLETION MESSAGE
# ==========================================

print("\n" + "=" * 55)
print("E-COMMERCE SALES & BUSINESS ANALYTICS")
print("PYTHON ANALYSIS COMPLETED SUCCESSFULLY!")
print("=" * 55)

print("\nGenerated visualizations:")
print("1. Monthly Revenue Chart")
print("2. Payment Method Chart")
print("3. Customer Review Chart")
print("4. Product Category Revenue Chart")
print("5. Top Sellers Chart")
print("6. Customer State Chart")
print("7. Delivery Performance Chart")

print("\nBusiness reports have been saved in the Python folder.")
print("\nPROJECT ANALYSIS FINISHED!")
print("=" * 55)

# 31ss. Close database connection
conn.close()

print("\n" + "=" * 50)
print("INITIAL DATA ANALYSIS COMPLETED SUCCESSFULLY!")
print("=" * 50)


