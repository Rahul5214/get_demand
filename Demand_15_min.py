import pandas as pd
import os
from datetime import datetime, timedelta

# Specify the folder path
Source_demand_folder_15_min = r"\\192.168.50.237\share\Dataonline\Kreate"  # 15 min data
# output_file = f'combined_Demand_data_{start_date}.csv'


# Get user input for start and end dates
start_date_input = input("Enter the start date (DD-MM-YYYY): ")
end_date_input = input("Enter the end date (DD-MM-YYYY): ")
# Convert input strings to datetime objects
start_date = datetime.strptime(start_date_input, "%d-%m-%Y")
end_date = datetime.strptime(end_date_input, "%d-%m-%Y")

output_file = f"Combined_Demand_Data_{start_date_input}_to_{end_date_input}.csv"


def get_demand_df(start_date, end_date):
    demand_df_list = []
    # Iterate over the date range
    for current_date in pd.date_range(start=start_date, end=end_date):
        # file_name = f"LOADACTUAL{current_date.strftime('%d-%m-%Y')}.csv"
        file_name = f"DATAACTUALTODAY{current_date.strftime('%d-%m-%Y')}.csv"
        file_path = os.path.join(Source_demand_folder_15_min, file_name)
        # print(file_path)
        # Check if the file exists before trying to read it
        if os.path.isfile(file_path):
            # Read the Excel file into a DataFrame
            df = pd.read_csv(file_path, nrows=96, usecols=range(11))
            df["Time"] = pd.to_numeric(df.iloc[:, 0], errors="coerce").fillna(0)
            df["Time"] = pd.to_datetime(df["Time"] * 24, unit="h").dt.strftime("%H:%M").astype(object)
            df.iloc[0, 0] = "00:00"
            # Add a new column with the current date
            df.insert(0, "Date", current_date.strftime("%d-%m-%Y"))
            demand_df_list.append(df)
        else:
            print(f"File not found: {file_name}")

        # Move to the previous day

    # Concatenate all DataFrames vertically
    if demand_df_list:
        combined_demand_df = pd.concat(demand_df_list, ignore_index=True)

        # print(combined_df)
        combined_demand_df.to_csv(output_file, index=False)
        print(f"Combined data saved to {output_file}")
        return combined_demand_df
    else:
        print("No files were found for the specified date range.")
        return None


combined_demand_df = get_demand_df(start_date, end_date)
