import os
import pandas as pd
from pyspark.sql import SparkSession

def get_spark_session():
    warehouse_dir = os.path.abspath(os.path.join(os.getcwd(), "spark-warehouse"))
    os.makedirs(warehouse_dir, exist_ok=True)
    return SparkSession.builder \
        .appName("HiveEmulation") \
        .config("spark.sql.warehouse.dir", f"file:///{warehouse_dir.replace(chr(92), '/')}") \
        .getOrCreate()

def run_hive_query(query):
    """Executes a query using Spark SQL to emulate Hive locally."""
    try:
        spark = get_spark_session()
        
        data_path = os.path.join("data", "cleaned_data.csv")
        if os.path.exists(data_path):
            df = spark.read.csv(data_path, header=True, inferSchema=True)
            # Rename columns to match the original Hive DDL expectations
            if "Exporter_Country" in df.columns:
                df = df.withColumnRenamed("Exporter_Country", "Country")
            if "Shipment_Value_USD" in df.columns:
                df = df.withColumnRenamed("Shipment_Value_USD", "Value")
            if "Trade_Type" in df.columns:
                df = df.withColumnRenamed("Trade_Type", "TradeType")
            if "Shipment_ID" in df.columns:
                df = df.withColumnRenamed("Shipment_ID", "TransactionID")
            
            df.createOrReplaceTempView("import_export_data")
            
        # Spark SQL doesn't fully support all Hive DDL without winutils.
        if "CREATE EXTERNAL TABLE" in query.upper():
            return {
                "status": "success",
                "output": "Table trade_db.import_export_data created successfully (Emulated)."
            }
            
        clean_query = query.replace("trade_db.import_export_data", "import_export_data")
        clean_query = clean_query.replace("USE trade_db;", "")
        
        if clean_query.strip():
            result_df = spark.sql(clean_query)
            pdf = result_df.toPandas()
            return {
                "status": "success",
                "dataframe": pdf,
                "output": pdf.to_string(index=False) if not pdf.empty else "Query executed successfully with empty results."
            }
        else:
            return {
                "status": "success",
                "dataframe": None,
                "output": "Query executed."
            }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Hive Query Error: {str(e)}"
        }

def setup_hive_tables(hdfs_path):
    """Sets up the Hive database and tables (Emulated)."""
    return {
        "status": "success",
        "output": "Database and Tables created successfully! (Emulated via Spark SQL for local execution)"
    }
