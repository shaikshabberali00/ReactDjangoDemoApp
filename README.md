# Django + React demo

A small product list: a **Django** JSON API (port 8000) and a **React** (Vite) page (port 5173).
Products are kept in memory, so there is no database to set up. Restarting the API resets the data.

## Run the API

```
python -m venv .venv
.venv\Scripts\activate          # Windows PowerShell. macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python manage.py runserver 8000
```

Check: open http://127.0.0.1:8000/api/health. You should see `{"status": "ok", ...}`.

## Run the React page

```
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. Keep the API running. The page lists, searches, adds and deletes products.

## Endpoints (for Ripple AI)

| Method | Path | Notes |
|---|---|---|
| GET | `/api/health` | Always 200 |
| GET | `/api/products` | `?search=`, `?page=`, `?limit=` |
| POST | `/api/products` | Body `{"name": "Pen", "price": 2.5}`, returns 201 |
| GET | `/api/products/1` | 404 if the id does not exist |
| PUT | `/api/products/1` | Same body as POST |
| DELETE | `/api/products/1` | 204 |
| GET | `/api/slow?ms=500` | Waits 500 ms (max 3000): shows up as slow in Ripple |
| GET | `/api/protected` | Needs header `x-api-key: demo-key-123`, else 401 |

`openapi.json` lists them all, so Ripple finds every endpoint when you import this repo.

## Test it with Ripple AI

1. Start the API (above) and confirm `/api/health` works in the browser.
2. In Ripple: **Import a project**, paste your GitHub link, **Clone & scan**.
3. Keep the Base URL `http://127.0.0.1:8000`, API key header `x-api-key`, then add it to Ripple.
4. In **Test Studio**, press **Try once** on `GET /api/products`: expect 200.
5. Run **Smoke**, then **Load**, on `/api/products`.
6. Run `/api/slow` and compare it with `/api/health` in **Compare Runs**.
7. Run `/api/protected` with no key (401), then with key `demo-key-123` (200).

Settings (all optional): copy `.env.example` and set `API_KEY`, `ALLOWED_HOSTS`, `SECRET_KEY`.
The dev server is for testing only. Do not expose it to the internet.
