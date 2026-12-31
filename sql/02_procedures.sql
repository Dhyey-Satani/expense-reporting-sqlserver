USE ExpenseDB;
GO
-- Copy only new transactions, so running the load twice is safe.
CREATE OR ALTER PROCEDURE dbo.usp_LoadExpenses AS
BEGIN
    SET NOCOUNT ON;
    INSERT INTO dbo.Expense (TxnId, ExpenseDate, Employee, Category, Merchant, PaymentMode, Amount)
    SELECT s.TxnId, s.ExpenseDate, s.Employee, s.Category, s.Merchant, s.PaymentMode, s.Amount
    FROM dbo.StagingExpense AS s
    WHERE NOT EXISTS (SELECT 1 FROM dbo.Expense AS e WHERE e.TxnId = s.TxnId);
END
GO
CREATE OR ALTER PROCEDURE dbo.usp_MonthlySummary @Year INT AS
BEGIN
    SET NOCOUNT ON;
    SELECT MONTH(ExpenseDate) AS MonthNo, Category,
           COUNT(*) AS Transactions, SUM(Amount) AS Total
    FROM dbo.Expense
    WHERE ExpenseDate >= DATEFROMPARTS(@Year, 1, 1)
      AND ExpenseDate <  DATEFROMPARTS(@Year + 1, 1, 1)
    GROUP BY MONTH(ExpenseDate), Category
    ORDER BY MonthNo, Total DESC;
END
GO
CREATE OR ALTER PROCEDURE dbo.usp_TopMerchants @Top INT = 5 AS
BEGIN
    SET NOCOUNT ON;
    WITH Totals AS (
        SELECT Merchant, SUM(Amount) AS Total FROM dbo.Expense GROUP BY Merchant
    )
    SELECT TOP (@Top) Merchant, Total, RANK() OVER (ORDER BY Total DESC) AS SpendRank
    FROM Totals
    ORDER BY Total DESC;
END
GO
CREATE OR ALTER VIEW dbo.vw_ExpenseReport AS
    SELECT TxnId, ExpenseDate, Employee, Category, Merchant, PaymentMode, Amount
    FROM dbo.Expense;
GO
