# Expense Reporting (Python + SQL Server)

Cleans an expense CSV with Python, loads it into SQL Server and reports on it with stored procedures.
All sample data is made up.

## Run
1. Install SQL Server (Developer or Express), SSMS and "ODBC Driver 18 for SQL Server".
2. In SSMS run `sql/01_schema.sql` once, then `sql/02_procedures.sql`.
3. `pip install -r requirements.txt`
4. Set the connection string (PowerShell, local server with Windows login):

       $env:SQLSERVER_CONN="Driver={ODBC Driver 18 for SQL Server};Server=localhost;Database=ExpenseDB;Trusted_Connection=yes;TrustServerCertificate=yes"

   For Express, use `Server=localhost\SQLEXPRESS`.
5. `python etl/load_expenses.py data/expenses_sample.csv` (add `--dry-run` to skip the database)
6. `EXEC dbo.usp_MonthlySummary @Year = 2026;` and `EXEC dbo.usp_TopMerchants;`

## Test
    python -m pytest

## Dashboard (next step)
Connect Tableau to `dbo.vw_ExpenseReport` and chart monthly spend by category, top merchants and payment mode split.
Tableau Public cannot connect to SQL Server, so export the view to CSV first.
