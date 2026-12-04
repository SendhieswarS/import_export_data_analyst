from pyspark.sql import SparkSession
from pyspark.sql.functions import col, sum as spark_sum, count, year, month
import os

def run_spark_analysis(input_path, output_dir):
    """Runs PySpark analysis on the cleaned data and saves outputs for Power BI."""
    try:
        spark = SparkSession.builder \
            .appName("ImportExportAnalysis") \
            .getOrCreate()
            
        print(f"Reading data from {input_path}")
        df = spark.read.csv(input_path, header=True, inferSchema=True)
        
        os.makedirs(output_dir, exist_ok=True)
        
        print("Calculating overall summary...")
        df.createOrReplaceTempView("trade_data")
        
        summary = spark.sql("""
            SELECT 
                SUM(CASE WHEN Trade_Type = 'Import' THEN Shipment_Value_USD ELSE 0 END) as TotalImportValue,
                SUM(CASE WHEN Trade_Type = 'Export' THEN Shipment_Value_USD ELSE 0 END) as TotalExportValue,
                COUNT(Shipment_ID) as TotalShipments,
                SUM(Quantity) as TotalQuantity
            FROM trade_data
        """)
        summary.toPandas().to_csv(f"{output_dir}/import_export_summary.csv", index=False)
        
        print("Calculating country-wise analysis...")
        country_analysis = spark.sql("""
            SELECT 
                Exporter_Country as Country,
                SUM(CASE WHEN Trade_Type = 'Import' THEN Shipment_Value_USD ELSE 0 END) as ImportValue,
                SUM(CASE WHEN Trade_Type = 'Export' THEN Shipment_Value_USD ELSE 0 END) as ExportValue,
                COUNT(Shipment_ID) as ShipmentCount
            FROM trade_data
            GROUP BY Exporter_Country
            ORDER BY ExportValue DESC
        """)
        country_analysis.toPandas().to_csv(f"{output_dir}/country_analysis.csv", index=False)
        
        print("Calculating product-wise analysis...")
        product_analysis = spark.sql("""
            SELECT 
                Product,
                SUM(Shipment_Value_USD) as TotalValue,
                SUM(Quantity) as TotalQuantity,
                COUNT(Shipment_ID) as ShipmentCount
            FROM trade_data
            GROUP BY Product
            ORDER BY TotalValue DESC
        """)
        product_analysis.toPandas().to_csv(f"{output_dir}/product_analysis.csv", index=False)
        
        print("Calculating port-wise analysis...")
        port_analysis = spark.sql("""
            SELECT 
                Port,
                SUM(Shipment_Value_USD) as TotalValue,
                COUNT(Shipment_ID) as ShipmentCount
            FROM trade_data
            GROUP BY Port
            ORDER BY ShipmentCount DESC
        """)
        port_analysis.toPandas().to_csv(f"{output_dir}/port_analysis.csv", index=False)
        
        print("Calculating time series analysis...")
        
        df_time = df.withColumn("Year", year("Date")).withColumn("Month", month("Date"))
        df_time.createOrReplaceTempView("trade_time_data")
        
        year_analysis = spark.sql("""
            SELECT 
                Year,
                SUM(CASE WHEN Trade_Type = 'Import' THEN Shipment_Value_USD ELSE 0 END) as ImportValue,
                SUM(CASE WHEN Trade_Type = 'Export' THEN Shipment_Value_USD ELSE 0 END) as ExportValue
            FROM trade_time_data
            GROUP BY Year
            ORDER BY Year
        """)
        year_analysis.toPandas().to_csv(f"{output_dir}/year_analysis.csv", index=False)
        
        monthly_analysis = spark.sql("""
            SELECT 
                Year, Month,
                SUM(Shipment_Value_USD) as TotalValue
            FROM trade_time_data
            GROUP BY Year, Month
            ORDER BY Year, Month
        """)
        monthly_analysis.toPandas().to_csv(f"{output_dir}/monthly_analysis.csv", index=False)
        
        spark.stop()
        
        return {
            "status": "success",
            "message": "Spark analysis completed successfully. Files saved to output directory."
        }
        
    except Exception as e:
        import traceback
        return {
            "status": "error",
            "message": f"Spark Analysis Error: {str(e)}",
            "traceback": traceback.format_exc()
        }
