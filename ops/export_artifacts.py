#!/usr/bin/env python3
"""Run ZoomCamp pipeline (once) and export threshold grid + artifacts/latest.json."""

from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PIPELINE_ROOT = Path(
    os.environ.get(
        "SMA_PIPELINE_ROOT",
        str(ROOT / "pipeline"),
    )
)

os.environ.setdefault("MPLCONFIGDIR", r"E:\IT_SPACES\AI\.cache\matplotlib")
os.environ.setdefault("XDG_CACHE_HOME", r"E:\IT_SPACES\AI\.cache")
os.environ.setdefault("TEMP", r"E:\IT_SPACES\AI\.cache\tmp")
os.environ.setdefault("TMP", r"E:\IT_SPACES\AI\.cache\tmp")

sys.path.insert(0, str(PIPELINE_ROOT))

from src.load_data import load_combined_parquet  # noqa: E402
from src.modeling import attach_predictions, build_labeled_frame, fit_random_forest  # noqa: E402
from src.holdout_export import (  # noqa: E402
    build_holdout_final_month_block,
    final_month_holdout_bounds,
    vector_simulate_test_window,
)
from src.simulation import latest_signals  # noqa: E402

# Lecture rule (Module 4). Ties in the selection window break toward this cutoff.
DEFAULT_THRESHOLD = 0.55
# Neighbor band only. A wider sweep would be a new search, not this desk.
THRESHOLDS = [0.55, 0.56, 0.57, 0.58, 0.59, 0.60]
BAND_REASON = (
    "Module 4 lecture rule is 0.55. The desk searches only the neighboring "
    "cutoffs 0.55–0.60, not a wider sweep."
)
SELECTION_RULE = (
    "On test dates through selection_cutoff_date, pick the highest CAGR. "
    "Ties: closer to 0.55, then the lower cutoff. The held-out month is not used."
)


def _signals_records(df) -> list[dict]:
    if df is None or len(df) == 0:
        return []
    out = []
    for row in df.itertuples(index=False):
        out.append(
            {
                "date": str(row.Date.date()) if hasattr(row.Date, "date") else str(row.Date),
                "ticker": str(row.Ticker),
                "ticker_type": str(getattr(row, "ticker_type", "")),
            }
        )
    return out


def _pick_threshold(grid: list[dict]) -> dict:
    """Selection-window metrics only. Hold-out numbers are not in `grid`."""

    def sort_key(row: dict) -> tuple:
        cagr = (row.get("simulation") or {}).get("cagr_approx")
        cagr_key = float(cagr) if cagr is not None else float("-inf")
        threshold = float(row["threshold"])
        return (cagr_key, -abs(threshold - DEFAULT_THRESHOLD), -threshold)

    return max(grid, key=sort_key)


def main() -> int:
    raw = load_combined_parquet()
    frame, features = build_labeled_frame(raw)
    _, proba = fit_random_forest(frame, features)

    bounds = final_month_holdout_bounds(frame)
    if not bounds["selection_cutoff_date"]:
        print("No test rows; cannot build a selection window.", file=sys.stderr)
        return 1
    sel_end = pd.Timestamp(bounds["selection_cutoff_date"])
    test_dates = frame.loc[frame.split == "test", "Date"]
    sel_start = pd.Timestamp(test_dates.min()).normalize()

    grid = []
    for t in THRESHOLDS:
        run_frame = frame.copy()
        run_frame, pred_col = attach_predictions(run_frame, proba, t)
        sim = vector_simulate_test_window(
            run_frame, pred_col, date_start=sel_start, date_end=sel_end
        )
        window = run_frame.loc[
            (run_frame["Date"] >= sel_start) & (run_frame["Date"] <= sel_end)
        ]
        sig_df = latest_signals(window, pred_col)
        grid.append(
            {
                "threshold": t,
                "pred_column": pred_col,
                "simulation": sim,
                "latest_signals": _signals_records(sig_df),
            }
        )

    chosen = _pick_threshold(grid)
    chosen_threshold = float(chosen["threshold"])
    run_frame, committed_pred = attach_predictions(frame.copy(), proba, chosen_threshold)
    holdout_final_month = build_holdout_final_month_block(
        run_frame,
        committed_pred,
        chosen_threshold,
    )
    payload = {
        "product": "Signal Desk",
        "generated_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "source": {
            "pipeline": "signal-desk/pipeline",
            "data_path_note": "Local parquet on E:; not stored in this repo",
        },
        "defaults": {"trade_notional_usd": 100.0, "fee_rate": 0.002},
        "default_threshold": chosen_threshold,
        "strategy": chosen["pred_column"],
        "rows": len(frame),
        "features": len(features),
        "simulation": chosen["simulation"],
        "latest_signals": chosen["latest_signals"],
        "threshold_grid": grid,
        "selection_cutoff_date": holdout_final_month.get("selection_cutoff_date"),
        "threshold_selection": {
            "band": THRESHOLDS,
            "band_reason": BAND_REASON,
            "rule": SELECTION_RULE,
            "window_start": sel_start.date().isoformat(),
            "window_end": bounds["selection_cutoff_date"],
            "chosen_threshold": chosen_threshold,
            "chosen_cagr_approx": (chosen.get("simulation") or {}).get("cagr_approx"),
        },
        "holdout_final_month": holdout_final_month,
        "threshold_grid_scope": {
            "label": "selection_window_preview",
            "window_start": sel_start.date().isoformat(),
            "window_end": bounds["selection_cutoff_date"],
            "note": (
                "Slider KPIs use test dates through selection_cutoff_date. "
                "The held-out final month is excluded."
            ),
        },
    }
    out = ROOT / "artifacts" / "latest.json"
    out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(
        f"Wrote {out} ({len(grid)} thresholds); "
        f"frozen τ {chosen_threshold} through {bounds['selection_cutoff_date']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())