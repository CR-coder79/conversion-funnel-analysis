# download_data.py - downloads the five funnel tables into data/.

# =============================================================================
# STEP 1 - Download the files
# =============================================================================
# What I did: Downloaded the tables from a public GitHub copy of the website
#   funnel dataset.
# Why: Keeps the data out of the repository while letting anyone rerun it.

import pathlib
import urllib.request

BASE_URL = "https://raw.githubusercontent.com/StephenPierzchajlo/Funnel-Analysis-And-Conversion-Rate/master/"
FILES = ["user_table.csv", "home_page_table.csv", "search_page_table.csv",
         "payment_page_table.csv", "payment_confirmation_table.csv"]

data_folder = pathlib.Path("data")
data_folder.mkdir(exist_ok=True)

for file_name in FILES:
    target = data_folder / file_name
    if not target.exists():
        urllib.request.urlretrieve(BASE_URL + file_name, target)
    print("have", file_name)

# How I checked the results: user_table.csv should have 90,400 users.
