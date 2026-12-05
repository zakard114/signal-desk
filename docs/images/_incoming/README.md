# Drop screenshot PNGs here

Copy your captures with these names, then from repo root:

```powershell
E:\IT_SPACES\AI\ZoomCamp\ML\.venv\Scripts\python.exe ops\ingest_screenshots.py
E:\IT_SPACES\AI\ZoomCamp\ML\.venv\Scripts\python.exe ops\annotate_desk_preview.py
```

| File | Target |
|------|--------|
| `desk-after-update.png` or `desk.png` | `docs/images/desk/desk-after-update.png` |
| `ops-inspector.png` | `docs/images/ops/` |
| `ops-log.png` | |
| `ops-api.png` | |
| `ops-grafana.png` | |

Calibrated callouts: `docs/images/desk/marker_coords.json` (viewport **1366×900**). Re-measure after a layout change.