# We are going to fix KXAAAGASM using this imputation file. We ran into a key issue, a lot of records are missing from KXAAAGASM
# This could negatively affect our models as they won't have much reliable training data and potentially get skewed so we must fix this.
# As of now, we don't know why the values are missing, potentially  and Yahoo Finance EIA just didn't update their records that day but its unlikely
# In the meantime before we test it, we could make a script to run a quick diagnostic on the dataset. We can write a script to create a CSV of just print out every single
# YYYY-DD-MM in which Yfinance and EIA values are missing from KXAAAGASM and maybe find a supplemental API

import csv

def run_diagnostic():
    print("Running diagnostic")
    count = 0
    with open("../master_series_sorted.csv", mode="r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            # date = row["date_in_days"]
            ticker = row["ticker"]
            if ticker.startswith("KXAAAGASM") and row["eia_gas_price"] == "" and row["rbob_close"] == "":
                # print(f"Incomplete Gas Price Values at {date}")
                count += 1
    print(f"There are {count} number of missing gas values/rows in this dataset")
    return count

missing_gas_count = run_diagnostic()

def compute_ratio(missing_count):
    count = 0
    with open("../master_series_sorted.csv", mode="r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            ticker = row["ticker"]
            if ticker.startswith("KXAAAGASM"):
                count += 1
    percentage_of_missing_prices = (missing_count / count) * 100
    print(f"There are {count} number of KXAAAGASM rows in this dataset, meaning that {round(percentage_of_missing_prices, 2)}% of gas prices are missing")

# After running this diagnostic (this is very bulky and unnecessary code in a lot of ways but for the purpose of practice I wrote out the whole thing)
# Our results showed us that around 29.48% of our Gas price data, at least in the ticker KXAAAGASM is missing from our dataset (3276 Missing out of 11112 Rows)
# This might not seem substantial however this accounts for both missing EIA price values and missing YFinance price values together, our percentage could be way
# higher if we only examine if either Yahoo Finance or EIA is missing.
# To fix this, I'll attempt to explore the data and maybe identify why these values are missing, if we cannot find a solution then I'll probably, using a supplemental API,
# Either fill both the gas futures close prices and gas prices individually or fill the rows with missing values in both columns and examine the ones with missing values in either or later

# RAW OUTPUT:
# Running diagnostic
#There are 3276 number of missing gas values/rows in this dataset
#There are 11112 number of KXAAAGASM rows in this dataset, meaning that 3.39% of gas prices are missing

# Next steps. 1. Examine why EIA was returning null values in the first place. 2. Find a solution (supplemental api or more targeted EIA and Yfinance acquisition records)
