from datetime import datetime
from pathlib import Path

import pandas as pd

from spike_cleaner import clean_spikes_online

start_date_str = "01-04-2025"
end_date_str = "31-03-2026"

start_date_obj = datetime.strptime(start_date_str, "%d-%m-%Y")
end_date_obj = datetime.strptime(end_date_str, "%d-%m-%Y")

Source_demand_folder_15_min = Path(r"\\192.168.50.237\share\Dataonline\Kreate")  # 15 min data
Source_demand_folder_5_min = Path(r"\\192.168.50.247\scadashare\Dataonline\LoadActual")  # 5 min data
output_dir = Path(r"D:\Automation codes main\get_demand\Combined_Demand_Data_dir")
output_dir.mkdir(exist_ok=True)
output_file_path_15_min = output_dir / f"15_min_Combined_Demand_Data_{start_date_str}_to_{end_date_str}.xlsx"
output_file_path_5_min = output_dir / f"5_min_Combined_Demand_Data_{start_date_str}_to_{end_date_str}.xlsx"


def get_demand_df(start_date_obj, end_date_obj, Source_demand_folder, output_file_path, file_name_str, row_nums, use_cols_num):
    demand_df_list = []
    # Iterate over the date range
    for current_date in pd.date_range(start=start_date_obj, end=end_date_obj):
        # file_name = f"LOADACTUAL{current_date.strftime('%d-%m-%Y')}.csv"
        file_name = f"{file_name_str}{current_date.strftime('%d-%m-%Y')}.csv"
        file_path = Source_demand_folder / file_name
        # print(file_path)
        # Check if the file exists before trying to read it
        if file_path.is_file():
            df_raw = pd.read_csv(file_path, usecols=range(use_cols_num))
            if len(df_raw) < row_nums:
                print("Skipping incomplete file:", file_path.name)
                continue
            df = df_raw.iloc[:row_nums].copy()  # Ensure we only take the first 96 rows
            df["Block"] = range(1, row_nums + 1)
            df["slot"] = range(row_nums)
            # multiply slot by 15 to get minutes for 15-min data, and by 5 for 5-min data, write a if statement based on row_nums

            if row_nums == 96:
                df["minutes"] = df["slot"] * 15
            else:
                df["minutes"] = df["slot"] * 5
            df["Time"] = (df["minutes"] // 60).astype(str).str.zfill(2) + ":" + (df["minutes"] % 60).astype(str).str.zfill(2)
            df["Date"] = pd.to_datetime(file_path.stem.replace(file_name_str, ""), format="%d-%m-%Y")
            df["DateTime"] = pd.to_datetime(df["Date"].astype(str) + " " + df["Time"], dayfirst=False)

            df = df.drop(columns=["Block", "slot", "minutes", "Time", "Date"])
            df = df[["DateTime"] + [col for col in df.columns if col != "DateTime"]]

            demand_df_list.append(df)
        else:
            print(f"File not found: {file_name}")

        # Move to the previous day

    # Concatenate all DataFrames vertically
    if demand_df_list:
        combined_demand_df = pd.concat(demand_df_list, ignore_index=True)

    for col in combined_demand_df.columns:
        if col != "DateTime":
            combined_demand_df = clean_spikes_online(
                combined_demand_df, time_col="DateTime", value_col=col, tol=0.40, window=5, min_count=3, cleaned_col=f"{col}_C"
            )

    combined_demand_df.to_excel(output_file_path, index=False)
    print(f"✅ Cleaned Demand data saved to {output_file_path}")
    return combined_demand_df


def get_demand_15_min(start_date_obj, end_date_obj):
    start_date_str = start_date_obj.strftime("%d-%m-%Y")
    end_date_str = end_date_obj.strftime("%d-%m-%Y")
    output_file_path_15_min = output_dir / f"15_min_Combined_Demand_Data_{start_date_str}_to_{end_date_str}.xlsx"
    combined_demand_df = get_demand_df(start_date_obj, end_date_obj, Source_demand_folder_15_min, output_file_path_15_min, "DATAACTUALTODAY", 96, 11)
    return combined_demand_df


def get_demand_5_min(start_date_obj, end_date_obj):
    start_date_str = start_date_obj.strftime("%d-%m-%Y")
    end_date_str = end_date_obj.strftime("%d-%m-%Y")
    output_file_path_5_min = output_dir / f"5_min_Combined_Demand_Data_{start_date_str}_to_{end_date_str}.xlsx"
    combined_demand_df = get_demand_df(start_date_obj, end_date_obj, Source_demand_folder_5_min, output_file_path_5_min, "LOADACTUAL", 288, 12)
    return combined_demand_df


if __name__ == "__main__":
    print("Creating and combining 15 min demand data ...")
    combined_demand_15_min_df = get_demand_15_min(start_date_obj, end_date_obj)
    # print("Creating and combining 5 min demand data ...")
    # combined_demand_5_min_df = get_demand_5_min(start_date_obj, end_date_obj)

# print right tick emoji
