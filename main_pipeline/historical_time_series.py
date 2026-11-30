import dotenv
import csv
from datetime import datetime, timedelta
import requests
from ingestion import (
    base_url_fed as fred_url,
    fred_series_tickers as fred_tickers,
    energy_series_tickers as energy_tickers,
    base_url_energy as energy_url,
    FED_API_KEY
)

def get_fred_historical_data():
    date = datetime.now().strftime("%Y-%m-%d") # Parses our exact date into YYYY-MM-DD format
    lookback = (datetime.now() - timedelta(days=365 * 15)).strftime("%Y-%m-%d") # subtracts (365 * 15 from our exact date
    for series in fred_tickers:
        params = {
            "series_id": series,
            "api_key": FED_API_KEY,
            "file_type": "json",
            "realtime_start": date,
            "realtime_end": date,
            "observation_start": lookback,
            "observation_end": date,
            "sort_order": "desc",
            "limit": 1000
        }
        for attempt in range(3):
            try:
                response = requests.get(fred_url, params=params, timeout=(20, 30))
                response.raise_for_status()
            except requests.exceptions.RequestException:
                if attempt == 2:
                    raise