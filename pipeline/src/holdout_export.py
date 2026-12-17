"""Final calendar month of the test split — cutoff metadata and windowed sim metrics."""

from __future__ import annotations

import pandas as pd

from .config import FEE_RATE, TRADE_NOTIONAL


def final_month_holdout_bounds(frame: pd.DataFrame) -> dict[str, str | None]:
    """Last calendar month within split==test; selection ends the day before holdout starts."""
    test = frame.loc[frame.split == "test", "Date"]
    if test.empty:
        return {
            "selection_cutoff_date": None,
            "holdout_start_date": None,
            "holdout_end_date": None,
        }
    max_d = pd.Timestamp(test.max()).normalize()
    holdout_start = max_d.replace(day=1)
    if holdout_start > pd.Timestamp(test.min()).normalize():
        selection_cutoff = holdout_start - pd.Timedelta(days=1)
    else:
        # Test shorter than one month: still define a minimal holdout tail.
        holdout_start = max_d - pd.Timedelta(days=20)
        selection_cutoff = holdout_start - pd.Timedelta(days=1)
    return {
        "selection_cutoff_date": selection_cutoff.date().isoformat(),
        "holdout_start_date": holdout_start.date().isoformat(),
        "holdout_end_date": max_d.date().isoformat(),
    }


def _window_years(date_start: pd.Timestamp, date_end: pd.Timestamp) -> float:
    span = (date_end - date_start).days
    return max(span / 365.25, 1 / 365.25)


def vector_simulate_test_window(
    frame: pd.DataFrame,
    pred_col: str,
    *,
    date_start: pd.Timestamp,
    date_end: pd.Timestamp,
) -> dict:
    test_pos = (
        (frame.split == "test")
        & (frame.Date >= date_start)
        & (frame.Date <= date_end)
        & (frame[pred_col] == 1)
    )
    count = int(test_pos.sum())
    gross = (
        frame.loc[test_pos, pred_col] * TRADE_NOTIONAL * (frame.loc[test_pos, "growth_future_30d"] - 1)
    ).sum()
    fees = (-frame.loc[test_pos, pred_col] * TRADE_NOTIONAL * FEE_RATE).sum()
    net = float(gross + fees)
    daily = frame.loc[test_pos].groupby("Date")[pred_col].count()
    avg = float(daily.mean()) if count else None
    q75 = float(daily.quantile(0.75)) if count else None
    capital = TRADE_NOTIONAL * 30 * q75 if q75 else None
    years = _window_years(date_start, date_end)
    cagr = None
    if capital and capital > 0:
        cagr = float(((capital + net) / capital) ** (1 / years))
    return {
        "pred_column": pred_col,
        "test_trades": count,
        "avg_trades_per_day": avg,
        "q75_trades_per_day": q75,
        "assumed_capital_usd": capital,
        "net_pnl_usd": net,
        "cagr_approx": cagr,
        "window_years": years,
    }


def passive_baseline_test_window(
    frame: pd.DataFrame,
    *,
    date_start: pd.Timestamp,
    date_end: pd.Timestamp,
) -> dict:
    """One $100 buy per test row in the date window (no model filter)."""
    test = frame[
        (frame.split == "test") & (frame.Date >= date_start) & (frame.Date <= date_end)
    ].copy()
    n_rows = len(test)
    if not n_rows:
        return {
            "label": "passive_all_test_rows",
            "test_trades": 0,
            "net_pnl_usd": None,
            "cagr_approx": None,
            "assumed_capital_usd": None,
            "window_years": _window_years(date_start, date_end),
        }
    gross = (TRADE_NOTIONAL * (test["growth_future_30d"] - 1)).sum()
    fees = (-TRADE_NOTIONAL * FEE_RATE * n_rows)
    net = float(gross + fees)
    daily = test.groupby("Date").size()
    q75 = float(daily.quantile(0.75)) if len(daily) else None
    capital = TRADE_NOTIONAL * 30 * q75 if q75 else None
    years = _window_years(date_start, date_end)
    cagr = None
    if capital and capital > 0:
        cagr = float(((capital + net) / capital) ** (1 / years))
    return {
        "label": "passive_all_test_rows",
        "test_trades": n_rows,
        "net_pnl_usd": net,
        "cagr_approx": cagr,
        "assumed_capital_usd": capital,
        "window_years": years,
    }


def build_holdout_final_month_block(
    frame: pd.DataFrame,
    pred_col: str,
    committed_threshold: float,
) -> dict:
    bounds = final_month_holdout_bounds(frame)
    if not bounds["holdout_start_date"]:
        return {
            "committed_threshold": committed_threshold,
            "pred_column": pred_col,
            **bounds,
            "strategy": None,
            "passive": None,
            "note": "No test rows for hold-out window.",
        }
    start = pd.Timestamp(bounds["holdout_start_date"])
    end = pd.Timestamp(bounds["holdout_end_date"])
    strategy = vector_simulate_test_window(frame, pred_col, date_start=start, date_end=end)
    passive = passive_baseline_test_window(frame, date_start=start, date_end=end)
    strategy_beat_passive_cagr = None
    if (
        strategy.get("cagr_approx") is not None
        and passive.get("cagr_approx") is not None
        and passive["cagr_approx"] > 0
    ):
        strategy_beat_passive_cagr = bool(strategy["cagr_approx"] > passive["cagr_approx"])
    return {
        "committed_threshold": committed_threshold,
        "pred_column": pred_col,
        **bounds,
        "strategy": strategy,
        "passive": passive,
        "strategy_beat_passive_cagr": strategy_beat_passive_cagr,
        "note": (
            "Held-out metrics use the threshold frozen on the selection window. "
            "Slider previews use test dates through selection_cutoff_date only."
        ),
    }