USE trade_db;

CREATE EXTERNAL TABLE IF NOT EXISTS import_export_data (
    TransactionID STRING,
    Date STRING,
    TradeType STRING,
    Product STRING,
    Category STRING,
    Country STRING,
    Importer_Country STRING,
    Quantity INT,
    Weight_KG DOUBLE,
    Value DOUBLE,
    Port STRING,
    Shipping_Mode STRING
)
ROW FORMAT DELIMITED
FIELDS TERMINATED BY ','
STORED AS TEXTFILE
LOCATION '/user/import_export/';
