<<<<<<< HEAD
# Import-Export Data Analyst Using Hadoop

A comprehensive Big Data project utilizing Python, Hadoop, Spark, Hive, Streamlit, and Power BI.

## Project Structure
```text
import_export_data_analyst/
│
├── app.py                      # Main Streamlit application
├── requirements.txt            # Python dependencies
├── README.md                   # Project documentation
│
├── data/                       # Directory for raw and cleaned datasets
│   └── generate_dataset.py     # Script to generate synthetic data
│
├── src/                        # Core logic modules
│   ├── data_cleaning.py        # Python data cleaning logic
│   ├── hdfs_manager.py         # Hadoop HDFS interaction
│   ├── spark_analysis.py       # PySpark processing logic
│   ├── hive_analysis.py        # Hive integration
│   └── trade_insights.py       # Rule-based insights generation
│
├── hive/                       # Hive SQL scripts
│   ├── create_database.sql
│   ├── create_table.sql
│   └── analysis_queries.sql
│
└── output/                     # Generated CSV files for Power BI
```

## Setup Instructions

### 1. Prerequisites
- Python 3.8+
- Hadoop (HDFS) installed and running locally or on a cluster.
- Apache Spark installed.
- Apache Hive installed and configured.
- Power BI Desktop installed (Windows only).

### 2. Python Environment Setup
1. Open your terminal or command prompt.
2. Navigate to the project directory:
   ```bash
   cd import_export_data_analyst
   ```
3. Install the required Python packages:
   ```bash
   pip install -r requirements.txt
   ```

### 3. Generate the Dataset
Run the data generation script to create the synthetic `import_export.csv` file:
```bash
python data/generate_dataset.py
```

### 4. Running the Application
Launch the Streamlit web application:
```bash
streamlit run app.py
```
This will open the user interface in your web browser. Follow the steps in the sidebar from top to bottom.

## Power BI Integration

The Streamlit app will process the dataset using PySpark and save the analytical output files to the `output/` directory.

### Steps to Connect:
1. Open Power BI Desktop.
2. Click **Get Data** > **Text/CSV**.
3. Navigate to the `import_export_data_analyst/output/` directory.
4. Import the generated CSV files one by one (e.g., `import_export_summary.csv`, `country_analysis.csv`, etc.).
5. Once loaded, you can build your dashboard.

### Suggested Dashboard Layout:
```text
--------------------------------------------------
       IMPORT-EXPORT ANALYTICS DASHBOARD
--------------------------------------------------
[ KPI ] Total Imports  |  [ KPI ] Total Exports
[ KPI ] Shipments      |  [ KPI ] Quantity
--------------------------------------------------
[ Bar Chart ]            [ Line Chart ]
 Import vs Export         Year-wise Trade Trend
--------------------------------------------------
[ Column Chart ]         [ Column Chart ]
 Top Export Countries     Top Import Countries
--------------------------------------------------
[ Donut Chart ]          [ Table ]
 Top Products             Top Ports
--------------------------------------------------
               [ Text Box ]
              Trade Insights
--------------------------------------------------
```
Use the insights generated in the Streamlit app's "Trade Opportunity Insights" tab to populate the text box!
=======
# demo
#hi i am going to write about the python program
>>>>>>> b7a55752933f38853653e2bec9ef02e4658df089
