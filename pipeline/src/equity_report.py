"""Reproducible equity curve CSV + PNG (strategy vs passive on test period)."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from .benchmark import daily_trade_pnl, passive_daily_pnl
from .config import PROJECT_ROOT


def export_equity_curve(
    frame: pd.DataFrame,
    pred_col: str,
    out_dir: Path | None = None,
) -> dict:
    """
  Write docs/figures/equity_curve.csv and equity_curve.png.
  Cumulative curves sum daily net P&L ($100/trade, fee from config).
  """
    out_dir = Path(out_dir or PROJECT_ROOT / "docs" / "figures")
    out_dir.mkdir(parents=True, exist_ok=True)

    strat_daily = daily_trade_pnl(frame, pred_col)
    pass_daily = passive_daily_pnl(frame)
    if strat_daily.empty and pass_daily.empty:
        return {"png": None, "csv": None, "error": "no test-period rows"}

    idx = strat_daily.index.union(pass_daily.index).sort_values()
    daily = pd.DataFrame(
        {
            "strategy_daily_pnl_usd": strat_daily.reindex(idx, fill_value=0.0),
            "passive_daily_pnl_usd": pass_daily.reindex(idx, fill_value=0.0),
        },
        index=idx,
    )
    daily.index.name = "Date"
    daily["strategy_cum_pnl_usd"] = daily["strategy_daily_pnl_usd"].cumsum()
    daily["passive_cum_pnl_usd"] = daily["passive_daily_pnl_usd"].cumsum()

    csv_path = out_dir / "equity_curve.csv"
    daily.to_csv(csv_path)

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(
        daily.index,
        daily["strategy_cum_pnl_usd"],
        label=f"Strategy ({pred_col})",
        linewidth=1.8,
    )
    ax.plot(
        daily.index,
        daily["passive_cum_pnl_usd"],
        label="Passive (all test rows)",
        linewidth=1.8,
        alpha=0.85,
    )
    ax.set_xlabel("Date")
    ax.set_ylabel("Cumulative net P&L (USD)")
    ax.set_title("Test window — $100/trade, 0.2% fee per trade")
    ax.legend(loc="best")
    ax.grid(True, alpha=0.3)
    fig.autofmt_xdate()
    fig.tight_layout()
    png_path = out_dir / "equity_curve.png"
    fig.savefig(png_path, dpi=120)
    plt.close(fig)

    return {
        "png": str(png_path.resolve()),
        "csv": str(csv_path.resolve()),
        "pred_column": pred_col,
        "strategy_net_pnl_usd": float(daily["strategy_daily_pnl_usd"].sum()),
        "passive_net_pnl_usd": float(daily["passive_daily_pnl_usd"].sum()),
        "n_trading_days": int(len(daily)),
    }