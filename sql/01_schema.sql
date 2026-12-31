IF DB_ID('ExpenseDB') IS NULL CREATE DATABASE ExpenseDB;
GO
USE ExpenseDB;
GO
CREATE TABLE dbo.StagingExpense (
    TxnId       VARCHAR(20)   NOT NULL,
    ExpenseDate DATE          NOT NULL,
    Employee    NVARCHAR(100) NOT NULL,
    Category    NVARCHAR(100) NOT NULL,
    Merchant    NVARCHAR(150) NOT NULL,
    PaymentMode VARCHAR(20)   NOT NULL,
    Amount      DECIMAL(12,2) NOT NULL
);
CREATE TABLE dbo.Expense (
    TxnId       VARCHAR(20)   NOT NULL PRIMARY KEY,
    ExpenseDate DATE          NOT NULL,
    Employee    NVARCHAR(100) NOT NULL,
    Category    NVARCHAR(100) NOT NULL,
    Merchant    NVARCHAR(150) NOT NULL,
    PaymentMode VARCHAR(20)   NOT NULL,
    Amount      DECIMAL(12,2) NOT NULL CHECK (Amount > 0),
    LoadedAt    DATETIME2     NOT NULL DEFAULT SYSDATETIME()
);
CREATE INDEX IX_Expense_Date ON dbo.Expense (ExpenseDate) INCLUDE (Category, Amount);
GO
