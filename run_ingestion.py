import os
import requests
import pandas as pd

# The exact URLs built from your parameters
schemes = {
    "125497": "HDFC_Top_100_Direct",
    "119551": "SBI_Bluechip",
    "120503": "ICICI_Bluechip",
    "118632": "Nippon_Large_Cap",
    "119092": "Axis_Bluechip",
    "120841": "Kotak_Bluechip"
}

print("📥 Launching API Data Ingestion...")

# Make sure raw data folder exists
os.makedirs("data/raw", exist_ok=True)

for code, name in schemes.items():
    url = f"https://api.mfapi.in/mf/{code}"
    try:
        # Fetching raw JSON from the URL
        response = requests.get(url, timeout=15)
        raw_json = response.json()
        
        # Flattening the nested 'data' array into rows
        df = pd.DataFrame(raw_json['data'])
        
        # Injecting metadata fields as columns
        df['scheme_code'] = code
        df['scheme_name'] = raw_json['meta']['scheme_name']
        
        # Exporting directly to a clean CSV
        output_path = f"data/raw/{name}_raw.csv"
        df.to_csv(output_path, index=False)
        print(f"✅ Successfully created: {output_path}")
        
    except Exception as e:
        print(f"❌ Failed to process URL {url}. Error: {e}")

print("\n🎉 Day 1 API download task complete!")
