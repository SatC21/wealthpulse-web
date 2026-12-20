-- schema.sql — WealthPulse SQL Server Database & Table Schema (Sub-Task 3.1)

-- 1. Create the WealthPulseDB database if it does not exist yet
IF DB_ID('WealthPulseDB') IS NULL
BEGIN
    CREATE DATABASE WealthPulseDB;
END
GO

USE WealthPulseDB;
GO

-- 2. Create dbo.Expenses table
IF OBJECT_ID('dbo.Expenses', 'U') IS NULL
BEGIN
    CREATE TABLE dbo.Expenses (
        ExpenseID    INT IDENTITY(1,1) NOT NULL CONSTRAINT PK_Expenses PRIMARY KEY,
        Category     NVARCHAR(100)     NOT NULL,
        Amount       DECIMAL(10, 2)    NOT NULL CONSTRAINT CK_Expenses_Amount CHECK (Amount > 0),
        ExpenseDate  DATE              NOT NULL,
        CreatedAt    DATETIME2(0)      NOT NULL CONSTRAINT DF_Expenses_CreatedAt DEFAULT SYSUTCDATETIME()
    );
END
GO

-- 3. Create dbo.Watchlist table
IF OBJECT_ID('dbo.Watchlist', 'U') IS NULL
BEGIN
    CREATE TABLE dbo.Watchlist (
        WatchlistID  INT IDENTITY(1,1) NOT NULL CONSTRAINT PK_Watchlist PRIMARY KEY,
        Ticker       VARCHAR(15)       NOT NULL CONSTRAINT UQ_Watchlist_Ticker UNIQUE,
        CompanyName  NVARCHAR(100)     NOT NULL,
        TargetPrice  DECIMAL(10, 2)    NULL,
        AddedAt      DATETIME2(0)      NOT NULL CONSTRAINT DF_Watchlist_AddedAt DEFAULT SYSUTCDATETIME()
    );
END
GO

-- 4. Seed initial sample data only if tables are currently empty
IF NOT EXISTS (SELECT 1 FROM dbo.Expenses)
BEGIN
    INSERT INTO dbo.Expenses (Category, Amount, ExpenseDate)
    VALUES
        (N'Groceries',         145.50, '2026-12-15'),
        (N'Cloud Lab (Azure)',  18.25, '2026-12-17'),
        (N'Utilities',          92.00, '2026-12-18');
END
GO

IF NOT EXISTS (SELECT 1 FROM dbo.Watchlist)
BEGIN
    INSERT INTO dbo.Watchlist (Ticker, CompanyName, TargetPrice)
    VALUES
        ('MSFT', N'Microsoft', 438.20),
        ('NVDA', N'NVIDIA',    136.50),
        ('AMZN', N'Amazon',    225.10);
END
GO

-- 5. Verify tables and row counts
SELECT * FROM dbo.Expenses ORDER BY ExpenseDate DESC, ExpenseID DESC;
SELECT * FROM dbo.Watchlist ORDER BY WatchlistID ASC;
GO
