import os
import requests
import pandas as pd

# The 6 required schemes from your assignment guidelines
scheme_ids = {
    "125497": "HDFC_Top_100_Direct",
    "119551": "SBI_Bluechip",
    "120503": "ICICI_Bluechip",
    "118632": "Nippon_Large_Cap",
    "119092": "Axis_Bluechip",
    "120841": "Kotak_Bluechip"
}

print("⚡ Starting fresh API download...")

# Ensure your raw data directory is created cleanly
os.makedirs("data/raw", exist_ok=True)

for sid, name in scheme_ids.items():
    try:
        # Forcing the perfect canonical URL path
        url = f"https://api.mfapi.in/mf/{sid}"
        res = requests.get(url, timeout=15).json()
        
        # Flattening raw data to matching schema requirements
        df = pd.DataFrame(res['data'])
        df['scheme_code'] = sid
        df['scheme_name'] = res['meta']['scheme_name']
        
        # Outputting cleanly to files
        df.to_csv(f"data/raw/{name}_raw.csv", index=False)
        print(f"✅ Successfully downloaded: {name}_raw.csv")
    except Exception as e:
        print(f"❌ Execution failed for {name}: {e}")

print("\n🎉 Process complete! Check your data/raw folder.")

