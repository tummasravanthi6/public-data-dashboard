# Public Data Dashboard — PostgreSQL (Neon.tech)

## Setup Steps

### Step 1 — Create tables in Neon
Go to neon.tech → your project → SQL Editor
Paste setup.sql → Run

### Step 2 — Install Python packages
pip install -r collector/requirements.txt

### Step 3 — Run collector (fetches all 8 industries)
cd collector
python collector.py

### Step 4 — Run API
cd api
uvicorn api:app --reload --port 8000

### Step 5 — Run frontend
cd frontend
npm install
npm run dev
Open http://localhost:5173

## Deploy to cloud (share with anyone)
- API + Collector → Render.com (free)
- Frontend       → Vercel (free)
- Database       → Neon.tech (already set up)
