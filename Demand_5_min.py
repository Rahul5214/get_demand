import pandas as pd
import os
from datetime import datetime, timedelta
from pathlib import Path
from spike_cleaner import clean_spikes_online

col_nums = 288  # Number of 5-min intervals in a day
# Specify the folder path
Source_demand_folder_5_min = Path(r"\\192.168.50.247\scadashare\Dataonline\LoadActual")  # 5 min data
# output_file = f'combined_Demand_data_{start_date}.csv'


# Get user input for start and end dates
start_date_str = input("Enter the start date (DD-MM-YYYY): ")
end_date_str = input("Enter the end date (DD-MM-YYYY): ")

# start_date_str = "06-12-2025"
# end_date_str = "07-12-2025"
# Convert input strings to datetime objects
start_date = datetime.strptime(start_date_str, "%d-%m-%Y")
end_date = datetime.strptime(end_date_str, "%d-%m-%Y")
# create a folder
output_dir = Path("Combined_Demand_Data_dir")
output_dir.mkdir(exist_ok=True)

output_file_path = output_dir / f"5_min_Combined_Demand_Data_{start_date_str}_to_{end_date_str}.xlsx"


def get_demand_df(start_date, end_date):
    demand_df_list = []
    # Iterate over the date range
    for current_date in pd.date_range(start=start_date, end=end_date):
        # file_name = f"LOADACTUAL{current_date.strftime('%d-%m-%Y')}.csv"
        file_name = f"LOADACTUAL{current_date.strftime('%d-%m-%Y')}.csv"
        file_path = Source_demand_folder_5_min / file_name
        # print(file_path)
        # Check if the file exists before trying to read it
        if file_path.is_file():
            # Read the Excel file into a DataFrame
            # df = pd.read_csv(file_path, nrows=96, usecols=range(11))
            df_raw = pd.read_csv(file_path, usecols=range(12))
            if len(df_raw) < col_nums:
                print("Skipping incomplete file:", file_path.name)
                continue
            df = df_raw.iloc[:col_nums].copy()
            df["Block"] = range(1, col_nums + 1)
            df["slot"] = range(col_nums)
            df["minutes"] = df["slot"] * 5
            df["Time"] = (df["minutes"] // 60).astype(str).str.zfill(2) + ":" + (df["minutes"] % 60).astype(str).str.zfill(2)
            df["Date"] = pd.to_datetime(file_path.stem.replace("LOADACTUAL", ""), format="%d-%m-%Y")
            df["DateTime"] = pd.to_datetime(df["Date"].astype(str) + " " + df["Time"], dayfirst=False)

            # df["Time"] = pd.to_numeric(df.iloc[:, 0], errors="coerce").fillna(0)
            # df["Time"] = pd.to_datetime(df["Time"] * 24, unit="h").dt.strftime("%H:%M").astype(object)
            # df.iloc[0, 0] = "00:00"
            # Add a new column with the current date
            # df.insert(0, "Date", current_date.strftime("%d-%m-%Y"))
            df = df.drop(columns=["Block", "slot", "minutes", "Time", "Date"])
            df = df[["DateTime"] + [c for c in df.columns if c != "DateTime"]]

            demand_df_list.append(df)
        else:
            print(f"File not found: {file_name}")

        # Move to the previous day

    # Concatenate all DataFrames vertically
    if demand_df_list:
        combined_demand_df = pd.concat(demand_df_list, ignore_index=True)

        # print(combined_df)
        return combined_demand_df
    else:
        print("No files were found for the specified date range.")
        return None


print("Creating and combining 5 min demand data ...")
combined_demand_df = get_demand_df(start_date, end_date)
print("Cleaning spikes from combined data ...")
cleaned_past_demand_df = clean_spikes_online(combined_demand_df, time_col="DateTime", value_col="Total NR", tol=0.40, window=5, min_count=3, cleaned_col="Total NR_Cleaned")

cleaned_past_demand_df.to_excel(output_file_path, index=False)
print(f"Cleaned data saved to {output_file_path}")
