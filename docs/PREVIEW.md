# Signal Desk — screenshot pack

**Status:** Folded into root [README](../README.md) (hero, architecture infographic, desk + Ops). This file is the extended gallery and annotation notes.  
**Desk UI:** **v1.01** (hold-out panel, typed τ, `GET /v1/holdout`).  
**Pixel captures below:** mostly **capture v1** (2026-11-19) unless noted — tables include **v1.01** rows for live UI and the next re-capture.

---

## Hero (official — chart illustration)

Root [README](../README.md) uses this still only. UI appears in **Screenshots** below.

![Signal Desk — equity signals hero](./images/readme-hero-banner.jpg)

Optional alternate crop (not in README): `readme-hero-desk-crop.png` via `ops/crop_desk_hero.py`.

---

## Architecture (policy-refund style)

![Live path — Browser → FastAPI → artifacts/latest.json](./images/architecture/live-path-infographic-v1.jpg)

**Live path (short):** Browser (`static/`, Desk **v1.01**) → Render FastAPI → read `artifacts/latest.json` (grid + **holdout_final_month**) · Ops tab → `GET /ops/board` on the same process.  
**Offline (E: only):** `pipeline/` parquet → `ops/export_artifacts.py` → `latest.json`.

Technical graph (same system, code-oriented):

```mermaid
flowchart TD
    User["User / Reviewer"] --> Browser["Browser<br/>static/index.html + app.js"]
    Browser --> Desk["Signal Desk v1.01<br/>τ preview · hold-out · Update simulation"]
    Browser --> Ops["Ops overlay<br/>Inspector · Log · API · Grafana tab"]
    Desk --> API["FastAPI app/main.py<br/>GET /v1/*"]
    Ops --> Board["GET /ops/board<br/>app/audit.board_payload()"]
    API --> Artifact[("artifacts/latest.json<br/>grid 0.55–0.60 · holdout_final_month")]
    Board --> API
    Export["Offline (E: only)<br/>parquet → export_artifacts.py"] -.-> Artifact
    Render["Render web service<br/>signal-desk-c3dx.onrender.com"] --> API

    linkStyle default stroke:#d4a24c,stroke-width:1.5px

    style User fill:#0a0e12,color:#d8dce3,stroke:#d4a24c
    style Browser fill:#121820,color:#d8dce3,stroke:#d4a24c
    style Desk fill:#0f1419,color:#d8dce3,stroke:#6dcca4
    style Ops fill:#0f1419,color:#d8dce3,stroke:#6dcca4
    style API fill:#3d3424,color:#d8dce3,stroke:#d4a24c
    style Board fill:#121820,color:#d8dce3,stroke:#d4a24c
    style Artifact fill:#1e3a5f,color:#d8dce3,stroke:#60a5fa
    style Export fill:#0a0e12,color:#8b95a8,stroke:#64748b
    style Render fill:#0a0e12,color:#d8dce3,stroke:#d4a24c
```

**Request path (short):** drag or type τ → client preview from **full-test** grid → **Update simulation** → `GET /v1/simulation` + `GET /v1/signals/latest`. Held-out block from `GET /v1/holdout` (committed τ only). Ops **Grafana** tab → in-process audit (`/ops/board`), not a separate Grafana server on Render.

---

## Screenshots — how to read the desk

Dragging or typing previews the **desk** (top KPIs + Latest signals). **Held-out final month** does **not** move with the slider. **Update simulation** applies to the **system** (Ops, Recent runs). Red hint under the button: *Update simulation applies changes.*

### Desk (numbered)

![Desk — annotated callouts (v1 pixel baseline)](./images/desk/desk-annotated.png)

> **Image baseline capture v1** (slider only, no hold-out panel, no version badge). **Live v1.01** adds typed τ, scope hint, hold-out panel, and **v1.01** beside the title. Table rows **5b** and sub-fields under **2** describe v1.01 until you re-capture.

| # | UI element | What it does |
|---|------------|--------------|
| 1 | Hero **v1.01** + run-meta | Desk UI version badge (live); artifact `strategy` / `generated_at` |
| 2 | Probability threshold | Slider + **#threshold-exact**; **0.55–0.60** grid; preview snaps to nearest exported row |
| 3 | Notional / fee | Scale preview P&L and capital |
| 3b | Ticker filter | Filters **Latest signals** rows only (no Ops/API) |
| 4 | Update simulation / Reset | API commit; appends **Recent runs** |
| 5 | Preview scope + KPIs | `#sim-scope-hint` + `#kpis` — **full test** window only |
| 5b | Held-out final month | **v1.01** — `#holdout-panel`; committed τ vs passive; cutoff dates in `#holdout-meta` |
| 6 | Recent runs | Last runs in this session (up to 8) |
| 7 | Latest signals | Rows for active (preview) threshold |
| 8 | Ops | Inspector · Log · API · Grafana |

Plain capture (no numbers): [desk-after-update.png](./images/desk/desk-after-update.png) — **v1**; replace after v1.01 screencapture.

Callouts: **thin red neon ring (1px)**, **red digit**, centred with `anchor="mm"` — no fill, no white double stroke.

Re-annotate after layout changes:

```powershell
. E:\IT_SPACES\AI\scripts\use_e_drive.ps1
cd E:\IT_SPACES\AI\Projects\sma\us-equity-signals
# 1) Capture desk-after-update.png from live v1.01
# 2) Edit docs/images/desk/marker_coords.json (dom centers for 5b, typed τ if needed)
E:\IT_SPACES\AI\ZoomCamp\ML\.venv\Scripts\python.exe ops\annotate_desk_preview.py
```

### Ops tabs

![Inspector](./images/ops/ops-inspector.png)

![Log](./images/ops/ops-log.png)

![API](./images/ops/ops-api.png)

![Grafana tab](./images/ops/ops-grafana.png)

| Tab | Role |
|-----|------|
| Inspector | Last simulation snapshot, CAGR, pred column, artifact info |
| Log | API calls from this browser (desk + Ops) |
| API | Routes incl. **`GET /v1/holdout`**, **Try**, sample URL and last response |
| Grafana | In-app board from `GET /ops/board` (no external Grafana on Render) |

---

## Asset refresh

Replace `.jpg` hero/infographic with refined exports if you redraw in Figma. Re-capture desk from **live v1.01** after UI changes; update `marker_coords.json`; run `ops/annotate_desk_preview.py` for numbered callouts.