file = "15_min_Combined_Demand_Data_01-01-2022_to_05-04-2026.xlsx"

import pandas as pd
# remove blank rows from first column and save to a new excel file


df = pd.read_excel(file, sheet_name="Sheet2")

# remove blank rows from the first column
df = df.dropna(subset=[df.columns[0]])


# save the dataframe to a new excel filewithout the index
df.to_excel("15_min_Combined_Demand_Data_01-01-2022_to_05-04-2026_no_space.xlsx", index=False)
