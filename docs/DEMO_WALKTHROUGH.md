# Demo walkthrough (verify inputs change numbers)

Live: https://signal-desk-c3dx.onrender.com

Confirm the header badge reads **`Live · 6 thresholds`** and the hero shows **v1.01** beside the title. If it says **UI preview (mock)**, the API/artifact is unavailable — fix with [TROUBLESHOOTING.md](TROUBLESHOOTING.md).

## 1. Threshold (largest KPI swing)

The artifact stores **six cutoffs only**: **0.55, 0.56, 0.57, 0.58, 0.59, 0.60**. The API picks the **nearest** grid point (`app/sim_lookup.py`), so small moves between two points often look unchanged until you cross the midpoint (e.g. 0.554 → still 0.55).

| Threshold | ~Test trades | ~Net P&L (USD) | ~CAGR | Signals table |
|-----------|--------------|----------------|-------|----------------|
| **0.55** | 3756 | 12,984 | 1.128 | 3 tickers |
| **0.56** | 2780 | 9,897 | 1.101 | 2 (no RELIANCE) |
| **0.60** | 745 | 2,531 | 1.049 | 1 row |

**Steps:** drag inside **0.55–0.60** or type in **#threshold-exact** (same snap-to-grid preview) — top KPIs and **Snapshot signals** preview the selection window; the **held-out final month** panel stays on the **frozen** τ. Red hint under the button: *Update simulation applies changes.* Click **Update** to record the preview in Ops and Recent runs. That click does not move the hold-out. Each record appends one **Recent runs** line. Trades should drop as the cutoff rises; watch the signals table row count too.

## 1b. Held-out final month (v1.01 — does not follow slider)

After hold-out export, `#holdout-panel` shows strategy vs **passive** on the **last calendar month** of the test window only. `selection_cutoff_date` and window bounds appear in `#holdout-meta` (from `GET /v1/holdout`). Dragging τ changes **preview KPIs (5)** only — not this block. **Update simulation** sets the new committed τ for session history/Ops; artifact hold-out numbers are fixed until re-export.

## 2. Trade size (USD)

Scales **Net P&L** and **Assumed capital** only; **CAGR (approx.) unchanged** (client scaling in `static/app.js`).

| Notional @ 0.55 | Effect |
|-----------------|--------|
| **100** (default) | Baseline |
| **500** | ~5× P&L and capital |
| **50** | ~½ P&L and capital |

## 3. Fee rate

Weak effect on P&L (heuristic fee factor). Do not expect large KPI jumps; use threshold/notional for demos.

## Reset

**Reset inputs** restores threshold **0.55**, notional **100**, fee **0.002**, clears ticker filter, and re-runs simulation.

## 4. Ticker filter

Substring filter on the **Snapshot signals** table only (client-side). Does not change KPIs or Ops. After **Update** at the frozen threshold, try `RELIANCE`, then `ZZZZ` for an empty table.

## 5. Ops + Grafana (prove server activity)

1. Run two simulations: **0.55** then **0.60**.  
2. **Ops → Log** — green rows for `/v1/simulation` and `/v1/signals/latest`.  
3. **Ops → Grafana** — audit rows with **Thr** and **CAGR**; charts fill after a few requests.  
4. **Ops → API → Try** on `/v1/simulation` — JSON should match desk KPIs.

## Smoke URLs (no UI)

```text
GET /health
GET /v1/threshold-grid          → "count": 6, selection_cutoff_date (hold-out export)
GET /v1/holdout                 → holdout_final_month.strategy + .passive
GET /v1/simulation?threshold=0.60
GET /ops/board
```