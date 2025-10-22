import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

source_demand_file_15_min = Path(r"Combined_Demand_Data_01-01-2022_21-10-2025.csv")
output_graph_folder = Path("output_graphs1")
output_graph_folder.mkdir(exist_ok=True)
# Read CSV
df = pd.read_csv(source_demand_file_15_min, parse_dates=["Date"], dayfirst=True)

df["year"] = df["Date"].dt.year

states = ["Punjab", "Haryana", "Rajasthan", "Delhi", "UP", "Uttarakhand", "HP", "J&K", "CHD", "Total NR"]
years = [2022, 2023, 2024, 2025]

granularity_days = 1  # change to 10 or 15 for 10-day or 15-day average

for state in states:
    plt.figure(figsize=(14, 6))
    for year in years:
        # Filter data for this year
        df_year = df[df["year"] == year].set_index("Date")

        # Resample by granularity (7D, 10D, 15D)
        df_resampled = df_year[state].resample(f"{granularity_days}D").mean()
        df_resampled = df_year[state]

        # Replace year with a dummy year so all lines align Jan-Dec
        df_resampled.index = df_resampled.index.map(lambda x: x.replace(year=2000))

        # Plot
        plt.plot(df_resampled.index, df_resampled.values, label=str(year))

    plt.title(f"{state} Demand (2022-2025) - {granularity_days}-day average")
    plt.xlabel("Month")
    plt.ylabel("Demand (MW)")
    plt.xticks(pd.date_range("2000-01-01", "2000-12-31", freq="MS"), ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    # plt.show()
    # save
    plt.savefig(output_graph_folder / f"{state}_demand_{granularity_days}_day_average.png")
print("Graphs saved successfully.")
