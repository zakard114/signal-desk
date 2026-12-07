# Equity curve report (verify locally)

`pipeline/run.py` writes a **strategy vs passive** cumulative P&L chart after every full pipeline run.

## Outputs

| File | Purpose |
|------|---------|
| `pipeline/docs/figures/equity_curve.png` | Visual compare (test window) |
| `pipeline/docs/figures/equity_curve.csv` | Same series in CSV (`strategy_cum_pnl_usd`, `passive_cum_pnl_usd`) |

Passive = one $100 trade on **every** test row each day (same fee rule as simulation). Strategy = trades where `pred_rf_* == 1` at the configured threshold (default `pred_rf_0.55`).

## Run (PowerShell, E: paths)

From your clone root (e.g. `E:\IT_SPACES\AI\Projects\sma\us-equity-signals`):

```powershell
. E:\IT_SPACES\AI\scripts\use_e_drive.ps1
$env:SMA_DATA_PATH = "E:\IT_SPACES\AI\ZoomCamp\SMA\04\trading_strategy_and_simulation\stocks_df_combined_2026_09_18.parquet.brotli"
$env:MPLCONFIGDIR = "E:\IT_SPACES\AI\.cache\matplotlib"
$env:TEMP = "E:\IT_SPACES\AI\.cache\tmp"
$env:TMP = $env:TEMP
cd pipeline
# use your venv, e.g. E:\IT_SPACES\AI\ZoomCamp\ML\.venv\Scripts\Activate.ps1
python run.py
```

If `SMA_DATA_PATH` is wrong or missing, the run fails at load — fix the path first.

The PNG/CSV are written **after model fit + vector simulation**, before the slow exact `iterrows` step. You can open the chart while the rest of `run.py` still runs.

## Checklist (you can confirm without the live desk)

1. **Console** ends with `--- Equity report (reproducible) ---` and prints `png` / `csv` absolute paths.
2. **Open** `pipeline/docs/figures/equity_curve.png` — two lines, test-period dates on the X axis.
3. **Numbers** — console `strategy_net_pnl_usd` should match `strategy_daily_pnl_usd` sum in the CSV (last row `strategy_cum_pnl_usd` equals that sum).
4. **Cross-check** — `--- Simulation (primary vector) ---` `net_pnl` should match `strategy_net_pnl_usd` (same trades, full test window).
5. **Passive** — `passive_net_pnl_usd` in the equity block should match `passive baseline` `net_pnl_usd` from the comparison section.
6. **Re-run** — delete `equity_curve.png`, run `python run.py` again; file is recreated with a new timestamp.

Optional: commit the PNG/CSV only if you want reviewers to see the chart without local data (not required for grading).

See also: [`PIPELINE.md`](PIPELINE.md).