import pandas as pd
import os

def generate_insights(output_dir):
    """Generates simple rule-based insights from the processed output files."""
    insights = []
    
    try:
        country_df = pd.read_csv(os.path.join(output_dir, "country_analysis.csv"))
        product_df = pd.read_csv(os.path.join(output_dir, "product_analysis.csv"))
        port_df = pd.read_csv(os.path.join(output_dir, "port_analysis.csv"))
        
        highest_export = country_df.sort_values(by="ExportValue", ascending=False).iloc[0]
        insights.append(f"{highest_export['Country']} has the highest export activity in the dataset with a total value of ${highest_export['ExportValue']:,.2f}.")
        
        highest_import = country_df.sort_values(by="ImportValue", ascending=False).iloc[0]
        insights.append(f"{highest_import['Country']} is the top importer, recording a total import value of ${highest_import['ImportValue']:,.2f}.")
        
        most_traded_product = product_df.sort_values(by="TotalValue", ascending=False).iloc[0]
        insights.append(f"{most_traded_product['Product']} products are among the most frequently traded products by value (${most_traded_product['TotalValue']:,.2f}).")
        
        busiest_port = port_df.sort_values(by="ShipmentCount", ascending=False).iloc[0]
        insights.append(f"{busiest_port['Port']} is the busiest port based on a total of {busiest_port['ShipmentCount']} shipments.")
        
        insights.append("\nNote: These insights are based on historical data analysis and are not future predictions.")
        
        return insights
        
    except FileNotFoundError:
        return ["Error: Output files not found. Please run the Spark Analysis first."]
    except Exception as e:
        return [f"Error generating insights: {str(e)}"]
