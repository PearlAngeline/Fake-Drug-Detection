#!/usr/bin/env python3
"""
Load Medicine Data from Excel
This script reads medicine data from an Excel file and creates a database
with unique IDs for each medicine.
"""

import pandas as pd
import json
import os
from datetime import datetime

def load_medicine_data_from_excel(excel_file, output_file='medicine_database.json'):
    """
    Load medicine data from Excel file and create a database with IDs.
    
    Args:
        excel_file: Path to Excel file containing medicine data
        output_file: Output JSON file path (default: medicine_database.json)
    
    Expected Excel columns:
    - Any columns with medicine details (name, manufacturer, expiry, etc.)
    - The script will use all columns from the Excel file
    """
    
    if not os.path.exists(excel_file):
        print(f"Error: Excel file '{excel_file}' not found!")
        print("\nPlease place your Excel file in the project directory.")
        print("Expected format: Excel file with medicine details in columns")
        return None
    
    try:
        # Read Excel file
        print(f"Reading Excel file: {excel_file}")
        df = pd.read_excel(excel_file)
        
        print(f"Found {len(df)} rows in Excel file")
        print(f"Columns: {list(df.columns)}")
        
        # Create medicine database
        medicines = []
        
        # Check if 'id' or 'ID' column exists in Excel
        id_column = None
        for col in df.columns:
            if col.lower() == 'id':
                id_column = col
                break
        
        if id_column:
            print(f"✓ Found ID column: '{id_column}' - Using existing IDs from Excel")
        else:
            print("⚠ No 'id' column found - Will generate sequential IDs")
        
        for index, row in df.iterrows():
            # Use existing ID from Excel if available, otherwise generate one
            if id_column:
                # Use the ID from Excel (convert to string, handle NaN)
                if pd.isna(row[id_column]):
                    medicine_id = str(index + 1).zfill(6)
                    print(f"Warning: Row {index + 1} has empty ID, using generated ID: {medicine_id}")
                else:
                    medicine_id = str(row[id_column]).strip()
            else:
                # Generate unique ID for each medicine (using index + 1 for readability)
                medicine_id = str(index + 1).zfill(6)  # 6-digit ID (e.g., 000001, 000002)
            
            # Convert row to dictionary
            medicine_data = {
                'id': medicine_id,
                'timestamp': datetime.now().isoformat()
            }
            
            # Add all columns from Excel as medicine details (skip the ID column to avoid duplication)
            for column in df.columns:
                if column == id_column:  # Skip ID column as we already added it
                    continue
                value = row[column]
                # Handle NaN values
                if pd.isna(value):
                    medicine_data[column.lower().replace(' ', '_')] = None
                else:
                    medicine_data[column.lower().replace(' ', '_')] = str(value)
            
            medicines.append(medicine_data)
        
        # Save to JSON file
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(medicines, f, indent=2, ensure_ascii=False)
        
        print(f"\n✓ Successfully created medicine database!")
        print(f"✓ Total medicines: {len(medicines)}")
        print(f"✓ Database saved to: {output_file}")
        print(f"\nMedicine IDs range from: {medicines[0]['id']} to {medicines[-1]['id']}")
        
        # Show sample medicine
        if medicines:
            print(f"\nSample medicine (ID: {medicines[0]['id']}):")
            for key, value in list(medicines[0].items())[:5]:  # Show first 5 fields
                print(f"  {key}: {value}")
        
        return output_file
        
    except Exception as e:
        print(f"Error loading Excel file: {str(e)}")
        print("\nMake sure you have installed required packages:")
        print("  pip install pandas openpyxl")
        return None

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python load_medicine_data.py <excel_file> [output_file]")
        print("\nExample:")
        print("  python load_medicine_data.py medicines.xlsx")
        print("  python load_medicine_data.py medicines.xlsx medicine_database.json")
        print("\nNote: Place your Excel file in the project directory.")
        sys.exit(1)
    
    excel_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else 'medicine_database.json'
    
    load_medicine_data_from_excel(excel_file, output_file)

