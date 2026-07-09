from pathlib import Path
from itertools import product

import matplotlib.pyplot as plt
import pandas as pd


def hyperparameter_search(
    result: pd.DataFrame,
    k_values: list,
    loss_multipliers: list,
    win_multipliers: list,
    max_multipliers: list,
    output_dir: str = "output",
):

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    summary = []

    def run_backtest(df, k, loss_mult, win_mult, max_mult):

        multiplier = 1
        equity = 0

        position_size = []
        actual_profit = []
        equity_curve = []

        for r in df["profit"]:

            position_size.append(multiplier)

            pnl = r * multiplier
            actual_profit.append(pnl)

            equity += pnl
            equity_curve.append(equity)

            if r < 0:
                multiplier = 1

            else:
                multiplier = max(multiplier * win_mult, 1)

        bt = df.copy()
        bt["position_size"] = position_size
        bt["actual_profit"] = actual_profit
        bt["equity"] = equity_curve

        return bt

    for k, loss_mult, win_mult, max_mult in product(
        k_values,
        loss_multipliers,
        win_multipliers,
        max_multipliers,
    ):

        bt = run_backtest(
            result,
            k,
            loss_mult,
            win_mult,
            max_mult,
        )

        final_equity = bt["equity"].iloc[-1]
        max_position = bt["position_size"].max()
        total_profit = bt["actual_profit"].sum()
        win_rate = (bt["actual_profit"] > 0).mean() * 100

        summary.append(
            {
                "k": k,
                "loss_multiplier": loss_mult,
                "win_multiplier": win_mult,
                "max_multiplier": max_mult,
                "final_equity": final_equity,
                "total_profit": total_profit,
                "win_rate": win_rate,
                "max_position": max_position,
            }
        )

        filename = (
            f"k_{k}"
            f"_loss_{loss_mult}"
            f"_win_{win_mult}"
            f"_max_{max_mult}.png"
        )

        plt.figure(figsize=(12, 6))
        plt.plot(bt["equity"], linewidth=2)
        plt.grid(True)
        plt.xlabel("Trade")
        plt.ylabel("Equity (R)")
        plt.title(filename[:-4])
        plt.tight_layout()
        plt.savefig(output_path / filename, dpi=300)
        plt.close()

    summary = (
        pd.DataFrame(summary)
        .sort_values("final_equity", ascending=False)
        .reset_index(drop=True)
    )

    summary.to_csv(
        output_path / "hyperparameter_results.csv",
        index=False,
    )

    print("\nTop Results")
    print(summary.head(20))

    return summary