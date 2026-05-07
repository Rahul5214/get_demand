import requests
import pandas as pd
from datetime import datetime
import sys



output_file = "States_demand_and_shortage.xlsx"

# date_input_formatted = datetime.strptime(date_input, '%d-%m-%Y')
# Hardcoded state names corresponding to state IDs (you can update this list with your actual state names)
state_names = {
    25: "RAJASTHAN",
    26: "HARYANA",
    27: "UP",
    29: "DELHI",
    30: "HP",
    31: "J&K",
    32: "PUNJAB",
    33: "UTTARAKHAND",
}

hour_list = [i for i in range(24)]  # List of hours from 0 to 23

# Function to get demand and load shedding for a given date, hour, and state ID
def get_demand_and_load_shedding(date, state_ids):
    # formatted_date = date.strftime("%d-%m-%Y")
    date = "21-10-2025"
    url = f"https://reporting.nrldc.in/posocoapi/api/StgHourlyStateDataNR/GetStgHourlyStateData/{date}/32"
    # print(url)
    response = requests.get(url)

    if response.status_code == 200:
        # Parse the JSON content from the response
        data = response.json()

        # Prepare a list to hold the data for the DataFrame
        data_list = []

        for entry in data:
            state_id = entry["STATE_ID"]
            hour_id = entry["HOUR_ID"]

            # If the state_id matches one of the desired state_ids
            if state_id in state_ids and hour_id == hour:
                state_name = state_names.get(state_id, "Unknown State")
                demand_met = entry["DEMAND_MET"] if entry["DEMAND_MET"] is not None else 0
                shortage = entry["LOAD_SHEDDING"] if entry["LOAD_SHEDDING"] is not None else 0
                # print("Shortage:", shortage)
                # print("demand met:", demand_met)

                # Add this data to the list
                data_list.append(
                    {
                        "State": state_name,
                        "Demand Met": demand_met,
                        "Demand not met": shortage,
                        "Demand": demand_met + shortage,
                    }
                )

        # Create a DataFrame from the collected data
        df = pd.DataFrame(data_list)
        return df

    else:
        print(f"Failed to fetch data from the URL. Status code: {response.status_code}")
        return None


# List of state IDs (you can modify this list as per your requirement)
state_ids = [25, 26, 27, 29, 30, 31, 32, 33]

# Get the DataFrame with the relevant data
df = get_demand_and_load_shedding("21-10-2025", 25)

df = df[["State", "Demand", "Demand Met", "Demand not met"]]

# Display the DataFrame
if df is None:
    print("No data available.")


df.to_excel(output_file, index=False)
print(f"Data saved to {output_file}")
