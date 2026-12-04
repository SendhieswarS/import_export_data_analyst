import pandas as pd

def clean_data(input_path, output_path):
    """Cleans the dataset by handling missing values and duplicates."""
    try:
        df = pd.read_csv(input_path)
        
        initial_rows = len(df)
        df.drop_duplicates(inplace=True)
        dropped_duplicates = initial_rows - len(df)
        
        initial_rows = len(df)
        df.dropna(inplace=True)
        dropped_na = initial_rows - len(df)
        
        df['Date'] = pd.to_datetime(df['Date'])
        df['Quantity'] = df['Quantity'].astype(int)
        df['Shipment_Value_USD'] = df['Shipment_Value_USD'].astype(float)
        
        df.to_csv(output_path, index=False)
        
        return {
            "status": "success",
            "initial_rows": initial_rows + dropped_duplicates + dropped_na,
            "final_rows": len(df),
            "dropped_duplicates": dropped_duplicates,
            "dropped_missing_values": dropped_na,
            "message": "Data cleaned successfully."
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }
