from datetime import datetime
from pathlib import Path

import pandas as pd

from app.broker.delta.historical import HistoricalService
SYMBOL = "SOLUSD"
RESOLUTION = "4h"

history = HistoricalService()

candles = history.get_candles(
    symbol=SYMBOL,
    resolution=RESOLUTION,
    start=datetime(2025, 1, 1),
    end=datetime(2026, 8, 2),
)

# print(candles)
df = pd.DataFrame(candles)
# print(df)

# Convert Unix timestamp to Indian Standard Time
df["datetime"] = (
    pd.to_datetime(df["time"], unit="s", utc=True)
    .dt.tz_convert("Asia/Kolkata")
    .dt.strftime("%Y-%m-%d %H:%M:%S")
)

# Put datetime as the first column
df = df[
    [
        "datetime",
        "time",
        "open",
        "high",
        "low",
        "close",
        "volume",
    ]
]

# Create folder
folder = Path(f"data/{SYMBOL}/{RESOLUTION}")
folder.mkdir(parents=True, exist_ok=True)

# Save CSV
df.to_csv(folder / "candles.csv", index=False)

print(f"Saved {len(df)} candles.")