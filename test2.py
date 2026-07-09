import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from test import SYMBOL, RESOLUTION

df = pd.read_csv(f"data/{SYMBOL}/{RESOLUTION}/candles.csv")
df = df[::-1].copy()
df.reset_index(inplace = True, drop = True)
df = df.head(2000000).copy()
print(df)
# print(df.tail())

result = []
active_trade =  False
type = None
entry = None
entry_time = None
exit_time = None
max_exit = None
exit_price = None
sl = None

def reset():
    global active_trade, type, entry, entry_time, exit_time, max_exit, exit_price, sl
    
    active_trade = False
    entry = None
    type = None
    entry_time = None
    exit_time = None
    max_exit = None
    exit_price = None
    sl = None

lastrow = None

def check_buy(row, lastrow):
    if row['close'] > lastrow['high']:
        return True
    return False


def check_sell(row, lastrow):
    if row['close'] < lastrow['low']:
        return True
    return False


def handle_last_buy(row, lastrow):
    global active_trade, type, entry, entry_time, exit_time, max_exit, exit_price, sl
    if entry is None or sl is None or entry_time is None:
        return 
    
    if row['low'] < sl:
        max_exit = max(max_exit, row['high'])
        exit_price = sl
        exit_time = row["datetime"]
        result.append({"entry":entry,
                       "entry_time":entry_time,
                       "sl":sl,
                       "exit_time" : exit_time,
                       "type" : type,
                       "max_exit" : max_exit,
                       "exit_price" : exit_price})
        reset()

    elif check_sell(row, lastrow):
        max_exit = max(max_exit, row['high'])
        exit_price = row["close"]
        exit_time = row["datetime"]
        result.append({"entry":entry,
                       "entry_time":entry_time,
                       "sl":sl,
                       "exit_time" : exit_time,
                       "type" : type,
                       "max_exit" : max_exit,
                       "exit_price" : exit_price})
        reset()

    else:
        max_exit = max(max_exit, row['high'])



def handle_last_sell(row, lastrow):
    global active_trade, type, entry, entry_time, exit_time, max_exit, exit_price, sl
    if entry is None or sl is None or entry_time is None:
        return 
    
    if row['high'] > sl:
        max_exit = min(max_exit, row['low'])
        exit_price = sl
        exit_time = row["datetime"]
        result.append({"entry":entry,
                       "entry_time":entry_time,
                       "sl":sl,
                       "exit_time" : exit_time,
                       "type" : type,
                       "max_exit" : max_exit,
                       "exit_price" : exit_price})
        reset()

    elif check_buy(row, lastrow):
        max_exit = min(max_exit, row['low'])
        exit_price = row["close"]
        exit_time = row["datetime"]
        result.append({"entry":entry,
                       "entry_time":entry_time,
                       "sl":sl,
                       "exit_time" : exit_time,
                       "type" : type,
                       "max_exit" : max_exit,
                       "exit_price" : exit_price})
        reset()

    else:
        max_exit = min(max_exit, row['low'])

def place_trade(row, lastrow):
    global active_trade, type, entry, entry_time, exit_time, max_exit, exit_price, sl
    if active_trade == True:
        return 
    print(row["close"] < lastrow["low"], row["datetime"])
    if check_buy(row, lastrow):
        print("------")
        active_trade = True
        entry = row['close']
        sl = row['low']
        sl = sl - sl * 0.001
        entry_time = row["datetime"]
        type = "b"
        max_exit = entry

    if check_sell(row, lastrow):
        active_trade = True
        entry = row["close"]
        sl = row["high"]
        sl = sl + sl * 0.001
        entry_time = row["datetime"]
        type = "s"
        max_exit = entry


for i, row in df.iterrows():
    if lastrow is None:
        lastrow = row
        continue

    if active_trade:
        if type == 'b':
            handle_last_buy(row, lastrow)

        elif type == 's':
            handle_last_sell(row, lastrow)

    if active_trade == False:
        place_trade(row, lastrow)

    lastrow = row


from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# ----------------------------
# Create DataFrame
# ----------------------------

result = pd.DataFrame(result)

# ----------------------------
# Calculate R-Multiple
# ----------------------------

result['sl_pct'] = abs(result["entry"] - result["sl"])/result["entry"]*100
# result = result[(result["sl_pct"] > 0.2
                #  ) & (result["sl_pct"] < 0.6)]

result["profit"] = (
    result["exit_price"] - result["entry"]
) / (
    result["entry"] - result["sl"]
)

result["max_profit"] = (
    result["max_exit"] - result["entry"]
) / (
    result["entry"] - result["sl"]
)

# Cap winners at 1.5R
k = 1.5
result["profit"] = np.where(
    result["max_profit"] > k,
    k,
    result["profit"],
)

# ----------------------------
# Dynamic Position Sizing
# ----------------------------
from search import hyperparameter_search
# summary = hyperparameter_search(
#     result=result,
#     k=1.5,
#     loss_multipliers=[1.2, 1.5, 2, 3, 5],
#     win_multipliers=[0.1, 0.25, 0.5, 1],
#     max_multipliers=[4, 8, 16, 24],
#     output_dir="output",
# )

summary = hyperparameter_search(
    result=result,
    k_values=[1, 1.5, 2, 3, 5],
    loss_multipliers=[1],
    win_multipliers=[1,1.25,1.5],
    max_multipliers=[8],
    output_dir="output",
)