from collections import deque
from pathlib import Path

import numpy as np
import pandas as pd

# df = pd.read_excel("Week_Ahead_Forecast.xlsx")

# Set DateTime as index for time-based interpolation


def clean_spikes_online(df, time_col="DateTime", value_col=None, tol=0.12, window=5, min_count=3, cleaned_col=None):
    """
    One-pass, online spike cleaner.
    - Baseline = rolling mean of last `window` CLEANED values.
    - If current deviates > `tol` from baseline, replace with baseline.
    - Uses cleaned values to update baseline in real time.
    """
    out = df.copy()
    out[time_col] = pd.to_datetime(out[time_col])
    out = out.sort_values(time_col).reset_index(drop=True)

    y = pd.to_numeric(out[value_col], errors="coerce").to_numpy(dtype=float)
    n = len(y)

    cleaned = np.empty(n, dtype=float)
    is_spike = np.zeros(n, dtype=bool)
    hist = deque()  # last `window` cleaned values

    for i in range(n):
        xi = y[i]

        # If missing, carry as NaN and don't update baseline
        if not np.isfinite(xi):
            cleaned[i] = np.nan
            continue

        if len(hist) == 0:
            # First valid point initializes the baseline
            cleaned[i] = xi
            hist.append(cleaned[i])
            continue

        # Baseline: mean of last `window` cleaned points
        if len(hist) >= min_count:
            baseline = np.mean(hist)
        else:
            # Not enough history yet → use last cleaned point
            baseline = hist[-1]

        # Relative deviation from baseline
        denom = abs(baseline) if baseline != 0 else (abs(xi) if xi != 0 else 1.0)
        dev = abs(xi - baseline) / denom

        if dev > tol:
            # Spike → replace with baseline
            cleaned[i] = baseline
            is_spike[i] = True
        else:
            # Accept as normal
            cleaned[i] = xi

        # Update history with the CLEANED value
        hist.append(cleaned[i])
        if len(hist) > window:
            hist.popleft()

    out[cleaned_col] = cleaned
    # out["is_spike"] = is_spike
    return out


# ---- Usage on your sample ----
# df = pd.read_excel("your_file.xlsx")  # must have DateTime, Total NR
# result = clean_spikes_online(df, tol=0.10, window=5, min_count=3)
# print(result[["DateTime","Total NR","is_spike","Total_NR_Cleaned"]])


if __name__ == "__main__":
    # This code only runs if you run this file manually
    input_dir = Path("Combined_Demand_Data_dir")
    input_dir.mkdir(exist_ok=True)
    input_file = "Combined_Demand_Data_01-01-2022_to_07-12-2025.xlsx"
    input_file_path = Path(input_dir / input_file)
    df = pd.read_excel(input_file_path)
    outdf = clean_spikes_online(df, time_col="DateTime", value_col="Rajasthan", tol=0.35, window=5, min_count=3, cleaned_col="Rajasthan_Cleaned")
    output_file = Path(input_dir / f"Cleaned_{input_file}")
    outdf.to_excel(output_file, index=False)
    print(f"Cleaned data saved to {output_file}")
