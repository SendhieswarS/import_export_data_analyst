import streamlit as st
import pandas as pd
import os
from src.data_cleaning import clean_data
from src.hdfs_manager import upload_to_hdfs, list_hdfs_dir
from src.spark_analysis import run_spark_analysis
from src.hive_analysis import run_hive_query, setup_hive_tables
from src.trade_insights import generate_insights

st.set_page_config(page_title="Import-Export Data Analyst", layout="wide")

DATA_DIR = "data"
OUTPUT_DIR = "output"
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

st.title("🚢 Import-Export Data Analyst Using Hadoop & Spark")

st.sidebar.title("Navigation")
menu = ["Home", "Upload Dataset", "Data Cleaning", "Hadoop / HDFS", "Spark Analysis", "Hive Analysis", "Trade Opportunity Insights", "Power BI Integration"]
choice = st.sidebar.radio("Select Section", menu)

if choice == "Home":
    st.markdown("<h1 style='text-align: center; color: #1E3A8A;'>Project Overview</h1>", unsafe_allow_html=True)
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        ### Welcome to the **Import-Export Data Analyst** project! 🌍
        
        This application provides a comprehensive Big Data analytics pipeline to process, analyze, and gain insights from international trade data.
        """)
        
        st.info("""
        **Dataset Information:**
        The dataset contains transaction records of international trade, including:
        * 📅 **Date**
        * 🌐 **Country & Port**
        * 📦 **Product**
        * 🔄 **Trade Type** (Import/Export)
        * ⚖️ **Quantity & Value**
        """)

    with col2:
        st.markdown("### 🛠️ Technology Stack")
        st.markdown("""
        * 🐍 **Python**: Core logic
        * 🐘 **Hadoop / HDFS**: Distributed storage
        * ✨ **Apache Spark**: Large-scale data processing
        * 🐝 **Hive**: Data warehousing & SQL querying
        * 🎈 **Streamlit**: Interactive web application
        * 📊 **Power BI**: Interactive dashboards (Exportable)
        """)
        
    st.markdown("---")
    st.markdown("<h4 style='text-align: center;'>Get started by navigating to the <b>Upload Dataset</b> section from the sidebar! 👈</h4>", unsafe_allow_html=True)

elif choice == "Upload Dataset":
    st.header("Upload Dataset")
    uploaded_file = st.file_uploader("Upload CSV file", type=["csv"])
    
    if uploaded_file is not None:
        df = pd.read_csv(uploaded_file)
        
        raw_path = os.path.join(DATA_DIR, "uploaded_data.csv")
        df.to_csv(raw_path, index=False)
        
        st.success("File uploaded successfully!")
        st.write(f"**Number of records:** {len(df)}")
        
        st.subheader("Dataset Preview")
        st.dataframe(df.head(10))
        
        st.subheader("Columns Validation")
        st.write(df.columns.tolist())

elif choice == "Data Cleaning":
    st.header("Data Cleaning")
    
    raw_path = os.path.join(DATA_DIR, "uploaded_data.csv")
    clean_path = os.path.join(DATA_DIR, "cleaned_data.csv")
    
    if os.path.exists(raw_path):
        if st.button("Start Data Cleaning"):
            with st.spinner("Cleaning data..."):
                result = clean_data(raw_path, clean_path)
                
            if result["status"] == "success":
                st.success(result["message"])
                
                col1, col2, col3 = st.columns(3)
                col1.metric("Initial Rows", result["initial_rows"])
                col2.metric("Final Rows", result["final_rows"])
                col3.metric("Rows Removed", result["dropped_duplicates"] + result["dropped_missing_values"])
                
                st.write(f"Dropped Duplicates: {result['dropped_duplicates']}")
                st.write(f"Dropped Missing Values: {result['dropped_missing_values']}")
                
                st.subheader("Cleaned Data Preview")
                clean_df = pd.read_csv(clean_path)
                st.dataframe(clean_df.head())
            else:
                st.error(f"Error: {result['message']}")
    else:
        st.warning("Please upload a dataset first in the 'Upload Dataset' section.")

elif choice == "Hadoop / HDFS":
    st.header("Hadoop / HDFS Management")
    
    clean_path = os.path.join(DATA_DIR, "cleaned_data.csv")
    hdfs_dest = "/user/import_export/cleaned_data.csv"
    
    st.write("Upload the cleaned dataset to the Hadoop Distributed File System (HDFS).")
    
    if st.button("Upload to HDFS"):
        if os.path.exists(clean_path):
            with st.spinner("Uploading to HDFS..."):
                result = upload_to_hdfs(clean_path, hdfs_dest)
            
            if result["status"] == "success":
                st.success(result["message"])
            else:
                st.warning("Hadoop cluster is not available. Falling back to local files.")
                st.info(f"Details: {result['message']}")
        else:
            st.warning("Cleaned dataset not found. Please run the Data Cleaning step first.")
            
    if st.button("Check HDFS Status"):
        with st.spinner("Checking..."):
             result = list_hdfs_dir("/user/import_export/")
             if result["status"] == "success":
                 st.text(result["output"])
             else:
                 st.error(result["message"])

elif choice == "Spark Analysis":
    st.header("Apache Spark / PySpark Analysis")
    st.write("Perform distributed data processing and aggregation.")
    
    clean_path = os.path.join(DATA_DIR, "cleaned_data.csv")
    
    if os.path.exists(clean_path):
        if st.button("Run Spark Analysis"):
            with st.spinner("Initializing Spark Session and running analysis... This may take a moment."):
                result = run_spark_analysis(clean_path, OUTPUT_DIR)
                
            if result["status"] == "success":
                st.success(result["message"])
                
                st.subheader("Generated Output Files for Power BI:")
                files = os.listdir(OUTPUT_DIR)
                for f in files:
                    st.write(f"- {f}")
            else:
                st.error(result["message"])
    else:
        st.warning("Cleaned dataset not found. Please complete previous steps.")

elif choice == "Hive Analysis":
    st.header("Hive Data Warehousing")
    st.write("Execute SQL-like queries on the processed data using Apache Hive.")
    
    hdfs_dest = "/user/import_export/cleaned_data.csv"
    
    if st.button("Setup Hive Database & Table"):
        with st.spinner("Setting up Hive..."):
            result = setup_hive_tables(hdfs_dest)
            if result["status"] == "success":
                 st.success("Database and Tables created successfully!")
            else:
                 st.error(result["message"])
                 st.info("Ensure Hive is installed and running.")
                 
    st.subheader("Run Analytical Query")
    sample_queries = {
        "Top 5 Countries by Total Value": "SELECT Country, SUM(Value) AS TotalValue FROM trade_db.import_export_data GROUP BY Country ORDER BY TotalValue DESC LIMIT 5;",
        "Total Import/Export Value": "SELECT TradeType, SUM(Value) AS TotalValue FROM trade_db.import_export_data GROUP BY TradeType;",
        "Top 5 Export Countries by Quantity": "SELECT Country, SUM(Quantity) AS TotalExportQuantity FROM trade_db.import_export_data WHERE TradeType = 'Export' GROUP BY Country ORDER BY TotalExportQuantity DESC LIMIT 5;",
        "Top 5 Products by Value": "SELECT Product, SUM(Value) AS TotalValue FROM trade_db.import_export_data GROUP BY Product ORDER BY TotalValue DESC LIMIT 5;",
        "Top 5 Busiest Ports": "SELECT Port, COUNT(TransactionID) AS TotalShipments FROM trade_db.import_export_data GROUP BY Port ORDER BY TotalShipments DESC LIMIT 5;",
        "Custom Query": "SELECT Country, SUM(Value) FROM trade_db.import_export_data GROUP BY Country LIMIT 5;"
    }
    selected_sample = st.selectbox("Select a sample analytical query:", list(sample_queries.keys()))
    query = st.text_area("Enter HiveQL Query:", value=sample_queries[selected_sample], height=90)
    
    if st.button("Execute Query"):
        with st.spinner("Executing..."):
            result = run_hive_query(query)
            if result["status"] == "success":
                st.success("Query executed successfully!")
                df = result.get("dataframe")
                if df is not None and not df.empty:
                    st.write(f"**Results Table** ({len(df)} records):")
                    display_df = df.copy()
                    for col in display_df.select_dtypes(include=['float', 'float64']).columns:
                        display_df[col] = display_df[col].apply(lambda x: f"{x:,.2f}" if pd.notnull(x) else "")
                    st.dataframe(display_df, use_container_width=True)
                    
                    csv_data = df.to_csv(index=False).encode('utf-8')
                    st.download_button(
                        label="📥 Download Result as CSV",
                        data=csv_data,
                        file_name="hive_query_result.csv",
                        mime="text/csv",
                    )
                elif "output" in result and result["output"]:
                    st.info(result["output"])
            else:
                st.error(result["message"])

elif choice == "Trade Opportunity Insights":
    st.header("Trade Opportunity Insights")
    st.write("Rule-based insights derived from the processed data.")
    
    if st.button("Generate Insights"):
        insights = generate_insights(OUTPUT_DIR)
        
        for insight in insights:
            if "Error" in insight:
                st.error(insight)
            elif "Note:" in insight:
                st.info(insight)
            else:
                st.success(f"💡 {insight}")

elif choice == "Power BI Integration":
    st.header("📊 Power BI Integration & Analytics Dashboard")
    st.write("Connect PySpark outputs to Power BI Desktop or view the interactive dashboard below.")
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🚀 Launch Power BI Desktop"):
            import subprocess
            pbi_path = r"C:\Users\Sendhisware\AppData\Local\Microsoft\WindowsApps\PBIDesktopStore.exe"
            try:
                if os.path.exists(pbi_path):
                    subprocess.Popen([pbi_path])
                    st.success("Power BI Desktop launched successfully!")
                else:
                    os.system("start pbi")
                    st.success("Power BI command executed!")
            except Exception as e:
                st.error(f"Could not open Power BI Desktop: {e}")
                
    with col2:
        if st.button("📁 Open Output Folder in Explorer"):
            try:
                os.startfile(os.path.abspath(OUTPUT_DIR))
                st.success("Opened output folder in File Explorer!")
            except Exception as e:
                st.info(f"Output files location: {os.path.abspath(OUTPUT_DIR)}")

    with st.expander("ℹ️ Why do PySpark outputs appear with Excel icons in Windows?", expanded=True):
        st.markdown("""
        **Notice:**
        * PySpark produces **`.csv` (Comma Separated Values)** files, not Excel workbooks (`.xlsx`).
        * In Windows, `.csv` files default to opening with Microsoft Excel, which displays an Excel icon.
        * **Power BI directly imports these `.csv` files** to create dashboards.
        """)

    summary_file = os.path.join(OUTPUT_DIR, "import_export_summary.csv")
    country_file = os.path.join(OUTPUT_DIR, "country_analysis.csv")
    product_file = os.path.join(OUTPUT_DIR, "product_analysis.csv")
    port_file = os.path.join(OUTPUT_DIR, "port_analysis.csv")
    year_file = os.path.join(OUTPUT_DIR, "year_analysis.csv")
    
    if os.path.exists(summary_file):
        st.markdown("---")
        st.subheader("📈 Interactive Power BI-Style Dashboard Preview")
        
        sum_df = pd.read_csv(summary_file)
        kpi1, kpi2, kpi3, kpi4 = st.columns(4)
        kpi1.metric("Total Import Value", f"${sum_df['TotalImportValue'].iloc[0]:,.2f}")
        kpi2.metric("Total Export Value", f"${sum_df['TotalExportValue'].iloc[0]:,.2f}")
        kpi3.metric("Total Shipments", f"{int(sum_df['TotalShipments'].iloc[0]):,}")
        kpi4.metric("Total Quantity", f"{int(sum_df['TotalQuantity'].iloc[0]):,}")
        
        c1, c2 = st.columns(2)
        if os.path.exists(country_file):
            c_df = pd.read_csv(country_file)
            with c1:
                st.write("**Top Export Countries by Value**")
                top_exp = c_df[c_df['ExportValue'] > 0].sort_values(by="ExportValue", ascending=False).head(10)
                st.bar_chart(top_exp.set_index("Country")["ExportValue"])
            with c2:
                st.write("**Top Import Countries by Value**")
                top_imp = c_df[c_df['ImportValue'] > 0].sort_values(by="ImportValue", ascending=False).head(10)
                st.bar_chart(top_imp.set_index("Country")["ImportValue"])
                
        p1, p2 = st.columns(2)
        if os.path.exists(product_file):
            prod_df = pd.read_csv(product_file)
            with p1:
                st.write("**Top Products by Total Value**")
                st.bar_chart(prod_df.head(10).set_index("Product")["TotalValue"])
        if os.path.exists(port_file):
            port_df = pd.read_csv(port_file)
            with p2:
                st.write("**Top Ports by Shipment Count**")
                st.bar_chart(port_df.head(10).set_index("Port")["ShipmentCount"])

        if os.path.exists(year_file):
            yr_df = pd.read_csv(year_file)
            yr_df['Year'] = yr_df['Year'].astype(str)
            st.write("**Year-wise Import vs Export Value**")
            st.line_chart(yr_df.set_index("Year")[["ImportValue", "ExportValue"]])
    else:
        st.warning("Please run the 'Spark Analysis' step first to generate the analytical output files.")
        
    st.markdown("---")
    st.subheader("🛠️ Step-by-Step: How to load into Power BI Desktop")
    st.markdown("""
    1. **Open Power BI Desktop** (Click the **🚀 Launch Power BI Desktop** button above).
    2. In Power BI Desktop, click **Get data** > **Text/CSV**.
    3. Select any or all files from the `output/` folder:
       - `country_analysis.csv`
       - `import_export_summary.csv`
       - `product_analysis.csv`
       - `port_analysis.csv`
       - `year_analysis.csv`
    4. Click **Load** (Power BI will automatically load the dataset).
    5. Build your visualizations (Bar chart, Line chart, KPI Cards) and click **File > Save** to save as a `.pbix` report!
    """)


