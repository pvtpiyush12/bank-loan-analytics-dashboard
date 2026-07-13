# Bank Loan Analytics Dashboard

End-to-end credit-risk analysis on a simulated bank loan portfolio (5,000 loan applications, 2023–2024) — covering data cleaning, SQL risk analysis, Python EDA, and a Tableau dashboard.

## Objective
Evaluate loan portfolio health and credit risk: track funded amount, repayment, interest rate, DTI, and identify which loan grades / purposes / customer segments carry the highest default (charge-off) risk.

## Tools Used
- **Python** (Pandas, NumPy, Matplotlib) — data cleaning, EDA, visualizations
- **SQL** (SQLite) — aggregations, CASE logic, HAVING, subqueries
- **Tableau** — interactive dashboard (build instructions below)

## Project Structure
```
loan_data_raw.csv                    # raw (intentionally messy) source data
loan_data_clean.csv                  # cleaned dataset — import this into Tableau
analysis.py                          # data cleaning + EDA + chart generation
sql_loan_analysis_with_results.sql   # SQL queries with real query results
chart_*.png                          # exported visualizations
```

## Data Cleaning
- Standardized `State` codes (inconsistent casing, e.g. "up" → "UP")
- Cleaned `Purpose` field (trailing spaces, inconsistent casing/spacing)
- Filled missing `DTI` values with the column median
- Parsed `IssueDate` into proper datetime + Month fields

## Key Insights
- **5,000 applications | Rs 92.31 Cr total funded | Rs 105.28 Cr total repayment**
- **Avg interest rate: 11.88% | Avg DTI: 17.92%**
- **Portfolio health: 84.7% Good (Fully Paid) vs 15.3% Bad (Charged Off)** — Rs 13.98 Cr in charged-off exposure
- **Risk rises sharply with loan grade**: charge-off rate climbs from **12.6% (Grade A)** to **25.0% (Grade G)**, tracking almost linearly with interest rate
- **High-risk segment**: loans with both DTI and interest rate in the top 25% have a **25.6% charge-off rate** — nearly double the portfolio average (15.3%)
- **Credit Card and Home Improvement** loans carry the highest charge-off rates (~16.5%) among high-volume purposes — candidates for tighter underwriting

## How to Build the Tableau Dashboard
1. Open **Tableau Public** (free — download from [public.tableau.com](https://public.tableau.com)) or Tableau Desktop.
2. **Connect** → Text File → select `loan_data_clean.csv`.
3. Build 3 sheets, then combine into one dashboard:
   - **Sheet 1 (KPI cards):** Drag `LoanAmount` (SUM), `TotalRepayment` (SUM), `InterestRate` (AVG), `DTI` (AVG) onto separate Text/Card views.
   - **Sheet 2 (Bad Rate by Grade):** Columns = `Grade`, Rows = a calculated field `Bad Rate % = SUM(IF [LoanStatus]="Charged Off" THEN 1 ELSE 0 END) / COUNT([LoanID])`. Bar chart, color by Grade.
   - **Sheet 3 (Monthly Funding Trend):** Columns = `IssueDate` (Month), Rows = SUM(`LoanAmount`). Line chart.
   - **Sheet 4 (Portfolio Split):** `LoanStatus` as a pie chart of COUNT(`LoanID`).
4. Create a new **Dashboard**, drag all 4 sheets onto it, add filters for `Grade` and `Purpose`.
5. Publish to Tableau Public and copy the link into your resume/portfolio.

## How to Reproduce the Python/SQL Analysis
```bash
pip install pandas numpy matplotlib
python analysis.py
```

## Author
Piyush Dhyani — [LinkedIn](https://www.linkedin.com/in/piyush-dhyani-249b98354/) · [GitHub](https://github.com/pvtpiyush12)
