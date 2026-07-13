-- 1. Overall portfolio KPIs

SELECT COUNT(*) AS Total_Applications,
           SUM(LoanAmount) AS Total_Funded,
           ROUND(SUM(TotalRepayment),2) AS Total_Repayment,
           ROUND(AVG(InterestRate),2) AS Avg_Interest_Rate,
           ROUND(AVG(DTI),2) AS Avg_DTI
    FROM loans;


/* Result:

 Total_Applications  Total_Funded  Total_Repayment  Avg_Interest_Rate  Avg_DTI
               5000     923100000     1052769291.9              11.88    17.92

*/


-- 2. Good vs Bad loan split with % (CASE + subquery)

SELECT LoanStatus,
           COUNT(*) AS Loan_Count,
           ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM loans), 2) AS Pct_of_Total,
           SUM(LoanAmount) AS Total_Funded
    FROM loans
    GROUP BY LoanStatus;


/* Result:

 LoanStatus  Loan_Count  Pct_of_Total  Total_Funded
Charged Off         765          15.3     139800000
 Fully Paid        4235          84.7     783300000

*/


-- 3. Grade-wise risk summary (charge-off rate per grade)

SELECT Grade,
           COUNT(*) AS Applications,
           ROUND(AVG(InterestRate),2) AS Avg_Interest_Rate,
           ROUND(SUM(CASE WHEN LoanStatus='Charged Off' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS Bad_Rate_Pct
    FROM loans
    GROUP BY Grade
    ORDER BY Grade;


/* Result:

Grade  Applications  Avg_Interest_Rate  Bad_Rate_Pct
    A           872               7.53         12.61
    B          1267               9.59         12.08
    C          1095              11.52         15.43
    D           821              13.45         16.44
    E           480              15.98         20.63
    F           285              18.99         18.95
    G           180              21.95         25.00

*/


-- 4. Top 3 loan purposes by charge-off rate (having clause)

SELECT Purpose,
           COUNT(*) AS Applications,
           ROUND(SUM(CASE WHEN LoanStatus='Charged Off' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS Bad_Rate_Pct
    FROM loans
    GROUP BY Purpose
    HAVING Applications > 100
    ORDER BY Bad_Rate_Pct DESC
    LIMIT 3;


/* Result:

         Purpose  Applications  Bad_Rate_Pct
     credit_card           649         16.64
home_improvement           617         16.53
           other           631         15.85

*/


-- 5. High-risk segment: DTI and interest rate both above 75th percentile (correlated subquery)

SELECT COUNT(*) AS High_Risk_Loans,
           ROUND(SUM(CASE WHEN LoanStatus='Charged Off' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS Bad_Rate_Pct
    FROM loans
    WHERE DTI > (SELECT DTI FROM loans ORDER BY DTI LIMIT 1 OFFSET (SELECT CAST(COUNT(*)*0.75 AS INT) FROM loans))
      AND InterestRate > (SELECT InterestRate FROM loans ORDER BY InterestRate LIMIT 1 OFFSET (SELECT CAST(COUNT(*)*0.75 AS INT) FROM loans));


/* Result:

 High_Risk_Loans  Bad_Rate_Pct
             336          25.6

*/


-- 6. Monthly funding trend

SELECT strftime('%Y-%m', IssueDate) AS Month,
           SUM(LoanAmount) AS Monthly_Funded
    FROM loans
    GROUP BY Month
    ORDER BY Month;


/* Result:

  Month  Monthly_Funded
2023-01        46250000
2023-02        34000000
2023-03        42350000
2023-04        34400000
2023-05        34500000
2023-06        40650000
2023-07        38400000
2023-08        32800000
2023-09        36650000
2023-10        44950000
2023-11        41000000
2023-12        40150000
2024-01        39350000
2024-02        35450000
2024-03        39550000
2024-04        37800000
2024-05        38900000
2024-06        35350000
2024-07        39300000
2024-08        37250000
2024-09        44400000
2024-10        34000000
2024-11        36950000
2024-12        38700000

*/
