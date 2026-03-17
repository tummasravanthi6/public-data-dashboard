"""
FastAPI backend — PostgreSQL version
Run: uvicorn api:app --reload --port 8000
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import psycopg2
import psycopg2.extras
from datetime import datetime

app = FastAPI(title="Public Data Dashboard API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

DB_URL = "postgresql://neondb_owner:npg_8MxHJOAebwX7@ep-winter-leaf-a75qkrmk-pooler.ap-southeast-2.aws.neon.tech/neondb?sslmode=require"

def get_conn():
    return psycopg2.connect(DB_URL)

def rows_to_dict(cursor):
    cols = [c[0] for c in cursor.description]
    return [dict(zip(cols, row)) for row in cursor.fetchall()]

@app.get("/")
def root():
    return {"status": "ok", "time": str(datetime.now())}

@app.get("/api/crypto")
def get_crypto():
    conn = get_conn()
    cur  = conn.cursor()
    cur.execute("SELECT * FROM crypto ORDER BY market_cap DESC LIMIT 10")
    data = rows_to_dict(cur)
    conn.close()
    return data

@app.get("/api/finance")
def get_finance():
    conn = get_conn()
    cur  = conn.cursor()
    cur.execute("SELECT * FROM finance ORDER BY fetched_at DESC")
    data = rows_to_dict(cur)
    conn.close()
    return data

@app.get("/api/economy")
def get_economy():
    conn = get_conn()
    cur  = conn.cursor()
    cur.execute("SELECT * FROM economy ORDER BY country, indicator")
    data = rows_to_dict(cur)
    conn.close()
    return data

@app.get("/api/energy")
def get_energy():
    conn = get_conn()
    cur  = conn.cursor()
    cur.execute("SELECT * FROM energy ORDER BY fetched_at DESC")
    data = rows_to_dict(cur)
    conn.close()
    return data

@app.get("/api/climate")
def get_climate():
    conn = get_conn()
    cur  = conn.cursor()
    cur.execute("SELECT * FROM climate ORDER BY location, metric")
    data = rows_to_dict(cur)
    conn.close()
    return data

@app.get("/api/healthcare")
def get_healthcare():
    conn = get_conn()
    cur  = conn.cursor()
    cur.execute("SELECT * FROM healthcare ORDER BY indicator, country")
    data = rows_to_dict(cur)
    conn.close()
    return data

@app.get("/api/agriculture")
def get_agriculture():
    conn = get_conn()
    cur  = conn.cursor()
    cur.execute("SELECT * FROM agriculture ORDER BY commodity")
    data = rows_to_dict(cur)
    conn.close()
    return data

@app.get("/api/tech")
def get_tech():
    conn = get_conn()
    cur  = conn.cursor()
    cur.execute("SELECT * FROM tech ORDER BY value DESC")
    data = rows_to_dict(cur)
    conn.close()
    return data

@app.get("/api/last-updated")
def last_updated():
    conn = get_conn()
    cur  = conn.cursor()
    cur.execute("""
        SELECT DISTINCT ON (industry) industry, status, message, fetched_at
        FROM fetch_log
        ORDER BY industry, fetched_at DESC
    """)
    data = rows_to_dict(cur)
    conn.close()
    return data

@app.get("/api/summary")
def summary():
    conn = get_conn()
    cur  = conn.cursor()
    counts = {}
    for table in ['crypto','finance','economy','energy','climate','healthcare','agriculture','tech']:
        cur.execute(f"SELECT COUNT(*) FROM {table}")
        counts[table] = cur.fetchone()[0]
    cur.execute("SELECT MAX(fetched_at) FROM fetch_log WHERE status='OK'")
    last = cur.fetchone()[0]
    conn.close()
    return {"counts": counts, "last_updated": str(last)}
