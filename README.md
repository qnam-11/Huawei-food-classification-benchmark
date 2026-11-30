# Vietnamese Food Recognition

Upload one photo of a Vietnamese dish or drink. The app returns the top food
class, an estimated portion, and kcal / protein / carbs / fat for that portion.

- `backend/` — FastAPI + PyTorch/timm inference service
- `frontend/` — Next.js (App Router, TypeScript, Tailwind), English and Vietnamese labels

One model only: `swin_tiny_patch4_window7_224`, trained on 9 classes:
`com_tam`, `com_ga`, `pho`, `mi_quang`, `banh_xeo`, `cola`, `fanta`,
`matcha_latte`, `bia`.

## Requirements

- Python 3.11 with the `huawei-food` conda env (torch 2.8.0, timm 1.0.30)
- Node.js 20.9+

## Backend

```powershell
conda activate huawei-food
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

The checkpoint must be at
`backend/checkpoints/swin_tiny_patch4_window7_224/best.pt`. It is gitignored,
so copy it from `training/export/khanh9_nam_swin_tiny/best.pt`.

Configuration lives in `backend/.env` (copy `.env.example`). Defaults:
`UNKNOWN_THRESHOLD=0.32`, `MAX_UPLOAD_MB=10`, `DEVICE=auto`, and
`KB_PATH=data/Food and Drink Knowledge Base.csv`.

On startup the app loads the checkpoint and the knowledge-base CSV, then checks
that every model class has a `verified = True` KB row. It stops with an error if
one is missing.

### API

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | status, device, class count |
| POST | `/api/analyze` | `multipart/form-data` with one `file` |

Successful response:

```json
{
  "unknown": false,
  "prediction": {
    "class": "pho",
    "name_vi": "Phở",
    "name_en": "Beef noodle soup",
    "confidence": 0.93
  },
  "volume": { "value": 600, "unit": "g", "method": "kb_baseline", "label": "estimate" },
  "nutrition": {
    "total": { "kcal": 498, "protein_g": 30.0, "carb_g": 60.0, "fat_g": 15.0 },
    "per_100g": { "kcal": 83, "protein_g": 5.0, "carb_g": 10.0, "fat_g": 2.5 }
  },
  "kb_verified": true
}
```

Below the threshold the response is
`{ "unknown": true, "message": { "en": "...", "vi": "..." }, "kb_verified": false }`.

### How the numbers are made

- Portion: the verified KB serving for the predicted class. Drinks report ml
  (`serving_g / density_g_ml`); food reports g.
- Macros: `grams / 100 × per-100g value` from the KB. Drinks are converted from
  ml to grams with the KB density.
- kcal is an integer; macros are rounded to 1 decimal.
- No learned or area-scaling volume model is used.

### Tests

```powershell
cd backend
conda run -n huawei-food pytest
```

`training/data/test` has 36 labelled photos (4 per class). The current
checkpoint scores 35/36.

## Frontend

```powershell
cd frontend
npm install
copy .env.local.example .env.local     # NEXT_PUBLIC_API_URL=http://localhost:8000
npm run dev
```

Open <http://localhost:3000>. The language toggle (EN / VI) changes labels
only; food names are always shown in Vietnamese with the English name below.

## Known limits

- One image at a time, top-1 only. No history or multi-meal tracker.
- Portions are KB estimates, not measured from the photo.
- Softmax confidence is a tunable filter, not a true probability. A confident
  wrong answer can pass the threshold.
- `UNKNOWN_THRESHOLD=0.32` is tuned so all 36 test photos are recognized. The
  two non-food fixtures score 0.14 and 0.30, so real non-food photos can still
  slip through. Raise the threshold for stricter rejection.
- Local demo only. Deployment is not configured yet.
