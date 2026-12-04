USE trade_db;

-- 1. Total Import/Export Value
SELECT TradeType, SUM(Value) AS TotalValue
FROM import_export_data
GROUP BY TradeType;

-- 2. Top 5 Countries by Export Volume
SELECT Country, SUM(Quantity) AS TotalExportQuantity
FROM import_export_data
WHERE TradeType = 'Export'
GROUP BY Country
ORDER BY TotalExportQuantity DESC
LIMIT 5;

-- 3. Top Products by Value
SELECT Product, SUM(Value) AS TotalValue
FROM import_export_data
GROUP BY Product
ORDER BY TotalValue DESC
LIMIT 5;

-- 4. Busiest Ports
SELECT Port, COUNT(TransactionID) AS TotalShipments
FROM import_export_data
GROUP BY Port
ORDER BY TotalShipments DESC
LIMIT 5;
