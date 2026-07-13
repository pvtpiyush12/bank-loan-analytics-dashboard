"""
Bank Loan Analytics
====================
Goal: Clean raw loan-application data, evaluate portfolio health and
credit risk, and surface KPIs for a loan-analytics dashboard.

Author: Piyush Dhyani
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# ---------------------------------------------------------
# 1. LOAD RAW DATA
# ---------------------------------------------------------
df = pd.read_csv("loan_data_raw.csv")
print("Raw shape:", df.shape)

# ---------------------------------------------------------
# 2. DATA CLEANING
# ---------------------------------------------------------
# 2a. State code has inconsistent casing
df["State"] = df["State"].str.strip().str.upper()

# 2b. Purpose has trailing spaces / inconsistent formatting
df["Purpose"] = df["Purpose"].str.strip().str.lower().str.replace(" ", "_")

# 2c. DTI has missing values -> impute with median (robust to outliers)
df["DTI"] = df["DTI"].fillna(df["DTI"].median())

# 2d. Parse dates
df["IssueDate"] = pd.to_datetime(df["IssueDate"])
df["IssueMonth"] = df["IssueDate"].dt.to_period("M").astype(str)

# 2e. Sanity checks
assert df["State"].str.len().max() == 2
assert df["DTI"].isna().sum() == 0
print("Cleaned shape:", df.shape)

df.to_csv("loan_data_clean.csv", index=False)

# ---------------------------------------------------------
# 3. KPI SUMMARY
# ---------------------------------------------------------
total_applications = len(df)
total_funded = df["LoanAmount"].sum()
total_repayment = df["TotalRepayment"].sum()
avg_interest_rate = df["InterestRate"].mean()
avg_dti = df["DTI"].mean()

good_loans = df[df["LoanStatus"] == "Fully Paid"]
bad_loans = df[df["LoanStatus"] == "Charged Off"]
good_pct = len(good_loans) / total_applications * 100
bad_pct = len(bad_loans) / total_applications * 100
charged_off_exposure = bad_loans["LoanAmount"].sum()

print("\n--- KPI SUMMARY ---")
print(f"Total Applications      : {total_applications:,}")
print(f"Total Funded Amount     : Rs {total_funded:,.0f}")
print(f"Total Repayment         : Rs {total_repayment:,.0f}")
print(f"Avg Interest Rate       : {avg_interest_rate:.2f}%")
print(f"Avg DTI                 : {avg_dti:.2f}%")
print(f"Good Loans (Fully Paid) : {good_pct:.2f}%")
print(f"Bad Loans (Charged Off) : {bad_pct:.2f}%")
print(f"Charged-Off Exposure    : Rs {charged_off_exposure:,.0f}")

# ---------------------------------------------------------
# 4. RISK SEGMENTATION
# ---------------------------------------------------------
grade_summary = (
    df.groupby("Grade")
    .agg(Applications=("LoanID", "count"),
         Total_Funded=("LoanAmount", "sum"),
         Avg_Interest_Rate=("InterestRate", "mean"),
         Bad_Rate_Pct=("LoanStatus", lambda x: (x == "Charged Off").mean() * 100))
    .sort_index()
)
print("\n--- GRADE-WISE RISK SUMMARY ---")
print(grade_summary)

purpose_summary = (
    df.groupby("Purpose")
    .agg(Applications=("LoanID", "count"), Total_Funded=("LoanAmount", "sum"),
         Bad_Rate_Pct=("LoanStatus", lambda x: (x == "Charged Off").mean() * 100))
    .sort_values("Total_Funded", ascending=False)
)
print("\n--- PURPOSE-WISE SUMMARY ---")
print(purpose_summary)

monthly_trend = df.groupby("IssueMonth")["LoanAmount"].sum().sort_index()

# High DTI + high interest -> flag as high risk segment
high_risk = df[(df["DTI"] > df["DTI"].quantile(0.75)) & (df["InterestRate"] > df["InterestRate"].quantile(0.75))]
high_risk_bad_rate = (high_risk["LoanStatus"] == "Charged Off").mean() * 100
overall_bad_rate = bad_pct
print(f"\nHigh-DTI + High-Rate segment: {len(high_risk)} loans, bad rate = {high_risk_bad_rate:.2f}% "
      f"(vs overall {overall_bad_rate:.2f}%)")

# ---------------------------------------------------------
# 5. VISUALIZATIONS
# ---------------------------------------------------------
plt.style.use("seaborn-v0_8-whitegrid")

plt.figure(figsize=(10, 5))
monthly_trend.plot(kind="line", marker="o", color="#2563eb")
plt.title("Monthly Loan Funding Trend")
plt.ylabel("Loan Amount (Rs)")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig("chart_monthly_funding_trend.png", dpi=150)
plt.close()

plt.figure(figsize=(8, 5))
grade_summary["Bad_Rate_Pct"].plot(kind="bar", color="#dc2626")
plt.title("Charge-Off Rate by Loan Grade")
plt.ylabel("Bad Rate (%)")
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig("chart_badrate_by_grade.png", dpi=150)
plt.close()

plt.figure(figsize=(6, 6))
plt.pie([good_pct, bad_pct], labels=["Fully Paid", "Charged Off"], autopct="%1.1f%%",
        colors=["#16a34a", "#dc2626"])
plt.title("Loan Portfolio Health")
plt.tight_layout()
plt.savefig("chart_loan_status_split.png", dpi=150)
plt.close()

plt.figure(figsize=(8, 5))
purpose_summary["Total_Funded"].plot(kind="barh", color="#2563eb")
plt.title("Total Funded Amount by Loan Purpose")
plt.xlabel("Loan Amount (Rs)")
plt.tight_layout()
plt.savefig("chart_funding_by_purpose.png", dpi=150)
plt.close()

print("\nCharts saved. Analysis complete.")
