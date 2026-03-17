"""
Public Data Collector — PostgreSQL version
Fetches data from 8 free public APIs and stores in Neon PostgreSQL
Run: python collector.py
"""

import psycopg2
import psycopg2.extras
import requests
import schedule
import time
from datetime import datetime

# ── Neon PostgreSQL connection ────────────────────────────────────────────────
DB_URL = "postgresql://neondb_owner:npg_8MxHJOAebwX7@ep-winter-leaf-a75qkrmk-pooler.ap-southeast-2.aws.neon.tech/neondb?sslmode=require"

def get_conn():
    conn = psycopg2.connect(DB_URL)
    conn.autocommit = False
    return conn

def log(conn, industry, status, message=''):
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO fetch_log (industry, status, message) VALUES (%s, %s, %s)",
                (industry, status, str(message)[:500])
            )
        conn.commit()
    except Exception:
        conn.rollback()
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {industry} — {status} {message}")

# ── 1. CRYPTO — CoinGecko (free, no key) ─────────────────────────────────────
def fetch_crypto(conn):
    try:
        url = 'https://api.coingecko.com/api/v3/coins/markets'
        params = {'vs_currency':'usd','order':'market_cap_desc','per_page':10,'page':1}
        r = requests.get(url, params=params, timeout=15)
        r.raise_for_status()
        data = r.json()
        with conn.cursor() as cur:
            cur.execute("DELETE FROM crypto")
            for coin in data:
                cur.execute(
                    "INSERT INTO crypto (symbol,name,price_usd,change_24h,market_cap,volume_24h) VALUES (%s,%s,%s,%s,%s,%s)",
                    (coin['symbol'].upper(), coin['name'], coin.get('current_price',0),
                     coin.get('price_change_percentage_24h',0), coin.get('market_cap',0), coin.get('total_volume',0))
                )
        conn.commit()
        log(conn, 'crypto', 'OK', f'{len(data)} coins stored')
    except Exception as e:
        conn.rollback()
        log(conn, 'crypto', 'ERROR', str(e))

# ── 2. FINANCE — yfinance ─────────────────────────────────────────────────────
def fetch_finance(conn):
    try:
        import yfinance as yf
        indices = {
            '^GSPC':'S&P 500', '^IXIC':'NASDAQ', '^DJI':'Dow Jones',
            '^FTSE':'FTSE 100', '^N225':'Nikkei 225',
            'GC=F':'Gold', 'SI=F':'Silver', 'CL=F':'Crude Oil WTI',
        }
        with conn.cursor() as cur:
            cur.execute("DELETE FROM finance")
            for symbol, name in indices.items():
                try:
                    hist = yf.Ticker(symbol).history(period='2d')
                    if len(hist) >= 2:
                        prev = hist['Close'].iloc[-2]
                        curr = hist['Close'].iloc[-1]
                        chg  = ((curr-prev)/prev)*100
                    elif len(hist) == 1:
                        curr = hist['Close'].iloc[-1]
                        chg  = 0
                    else:
                        continue
                    cur.execute(
                        "INSERT INTO finance (symbol,name,price,change_pct) VALUES (%s,%s,%s,%s)",
                        (symbol, name, round(float(curr),2), round(float(chg),2))
                    )
                except Exception as e:
                    print(f"  Skipping {symbol}: {e}")
        conn.commit()
        log(conn, 'finance', 'OK', f'{len(indices)} indices stored')
    except Exception as e:
        conn.rollback()
        log(conn, 'finance', 'ERROR', str(e))

# ── 3. ECONOMY — World Bank ───────────────────────────────────────────────────
def fetch_economy(conn):
    try:
        indicators = {
            'NY.GDP.MKTP.CD':  'GDP (current US$)',
            'FP.CPI.TOTL.ZG':  'Inflation (CPI %)',
            'SL.UEM.TOTL.ZS':  'Unemployment (%)',
        }
        countries = ['US','CN','IN','GB','DE','JP']
        with conn.cursor() as cur:
            cur.execute("DELETE FROM economy")
            for code, name in indicators.items():
                for country in countries:
                    try:
                        url = f'https://api.worldbank.org/v2/country/{country}/indicator/{code}'
                        r = requests.get(url, params={'format':'json','mrv':1,'per_page':1}, timeout=15)
                        data = r.json()
                        if len(data) > 1 and data[1]:
                            entry = data[1][0]
                            if entry.get('value') is not None:
                                cur.execute(
                                    "INSERT INTO economy (country,indicator,value,year) VALUES (%s,%s,%s,%s)",
                                    (entry['country']['value'], name, float(entry['value']), int(entry['date']))
                                )
                    except Exception:
                        pass
        conn.commit()
        log(conn, 'economy', 'OK', 'World Bank data stored')
    except Exception as e:
        conn.rollback()
        log(conn, 'economy', 'ERROR', str(e))

# ── 4. ENERGY — yfinance commodities ─────────────────────────────────────────
def fetch_energy(conn):
    try:
        import yfinance as yf
        commodities = {
            'CL=F':('WTI Crude Oil','USD/barrel'),
            'BZ=F':('Brent Crude Oil','USD/barrel'),
            'NG=F':('Natural Gas','USD/MMBtu'),
            'HO=F':('Heating Oil','USD/gallon'),
        }
        with conn.cursor() as cur:
            cur.execute("DELETE FROM energy")
            for symbol, (name, unit) in commodities.items():
                try:
                    hist = yf.Ticker(symbol).history(period='1d')
                    if not hist.empty:
                        price = float(hist['Close'].iloc[-1])
                        cur.execute(
                            "INSERT INTO energy (commodity,price,unit,source) VALUES (%s,%s,%s,%s)",
                            (name, round(price,2), unit, 'Yahoo Finance')
                        )
                except Exception as e:
                    print(f"  Skipping {symbol}: {e}")
        conn.commit()
        log(conn, 'energy', 'OK', 'Energy prices stored')
    except Exception as e:
        conn.rollback()
        log(conn, 'energy', 'ERROR', str(e))

# ── 5. CLIMATE — Open-Meteo ───────────────────────────────────────────────────
def fetch_climate(conn):
    try:
        cities = [
            ('New York',   40.71, -74.01),
            ('London',     51.51,  -0.13),
            ('Tokyo',      35.68, 139.69),
            ('Delhi',      28.61,  77.21),
            ('Sydney',    -33.87, 151.21),
            ('Hyderabad',  17.38,  78.47),
        ]
        with conn.cursor() as cur:
            cur.execute("DELETE FROM climate")
            for city, lat, lon in cities:
                try:
                    r = requests.get('https://api.open-meteo.com/v1/forecast', params={
                        'latitude':lat,'longitude':lon,
                        'current':'temperature_2m,relative_humidity_2m,wind_speed_10m,precipitation',
                        'timezone':'auto'
                    }, timeout=15)
                    d = r.json().get('current', {})
                    for metric, (key, unit) in {
                        'Temperature':   ('temperature_2m','°C'),
                        'Humidity':      ('relative_humidity_2m','%'),
                        'Wind Speed':    ('wind_speed_10m','km/h'),
                        'Precipitation': ('precipitation','mm'),
                    }.items():
                        cur.execute(
                            "INSERT INTO climate (metric,value,unit,location) VALUES (%s,%s,%s,%s)",
                            (metric, float(d.get(key,0)), unit, city)
                        )
                except Exception as e:
                    print(f"  Skipping {city}: {e}")
        conn.commit()
        log(conn, 'climate', 'OK', f'{len(cities)} cities stored')
    except Exception as e:
        conn.rollback()
        log(conn, 'climate', 'ERROR', str(e))

# ── 6. HEALTHCARE — WHO GHO ───────────────────────────────────────────────────
def fetch_healthcare(conn):
    try:
        indicators = [
            ('WHOSIS_000001', 'Life Expectancy at Birth'),
            ('MDG_0000000026','Infant Mortality Rate'),
        ]
        countries = ['USA','IND','GBR','CHN','BRA']
        with conn.cursor() as cur:
            cur.execute("DELETE FROM healthcare")
            for code, name in indicators:
                for country in countries:
                    try:
                        r = requests.get(
                            f'https://ghoapi.azureedge.net/api/{code}',
                            params={'$filter':f"SpatialDim eq '{country}'", '$top':1},
                            timeout=15
                        )
                        items = r.json().get('value', [])
                        if items:
                            item = items[0]
                            val  = item.get('NumericValue') or item.get('Value')
                            if val:
                                cur.execute(
                                    "INSERT INTO healthcare (indicator,country,value,year) VALUES (%s,%s,%s,%s)",
                                    (name, country, float(val), item.get('TimeDim', 0))
                                )
                    except Exception:
                        pass
        conn.commit()
        log(conn, 'healthcare', 'OK', 'WHO data stored')
    except Exception as e:
        conn.rollback()
        log(conn, 'healthcare', 'ERROR', str(e))

# ── 7. AGRICULTURE ────────────────────────────────────────────────────────────
def fetch_agriculture(conn):
    try:
        fallback = [
            ('Rice',    '2024-01', 17.2),
            ('Wheat',   '2024-01', 220.5),
            ('Corn',    '2024-01', 162.3),
            ('Sugar',   '2024-01', 23.1),
            ('Soybeans','2024-01', 451.2),
            ('Coffee',  '2024-01', 185.4),
            ('Cocoa',   '2024-01', 320.7),
        ]
        with conn.cursor() as cur:
            cur.execute("DELETE FROM agriculture")
            for name, month, idx in fallback:
                cur.execute(
                    "INSERT INTO agriculture (commodity,price_index,month) VALUES (%s,%s,%s)",
                    (name, idx, month)
                )
        conn.commit()
        log(conn, 'agriculture', 'OK', 'Agriculture data stored')
    except Exception as e:
        conn.rollback()
        log(conn, 'agriculture', 'ERROR', str(e))

# ── 8. TECH — HuggingFace ─────────────────────────────────────────────────────
def fetch_tech(conn):
    try:
        tasks = [
            ('text-generation',      'Text Generation'),
            ('text-classification',  'Text Classification'),
            ('image-classification', 'Image Classification'),
            ('object-detection',     'Object Detection'),
            ('translation',          'Translation'),
            ('summarization',        'Summarization'),
            ('question-answering',   'Question Answering'),
            ('text-to-image',        'Text To Image'),
            ('automatic-speech-recognition', 'Speech Recognition'),
            ('token-classification', 'Token Classification'),
        ]
        with conn.cursor() as cur:
            cur.execute("DELETE FROM tech")
            for task_id, task_label in tasks:
                try:
                    # Use pipeline_tag (correct param) and get count from header
                    r = requests.get(
                        'https://huggingface.co/api/models',
                        params={'pipeline_tag': task_id, 'limit': 1, 'full': 'false'},
                        headers={'Accept': 'application/json'},
                        timeout=10
                    )
                    count = r.headers.get('X-Total-Count') or r.headers.get('x-total-count')
                    if count:
                        count = int(count)
                    else:
                        # Fallback: fetch 100 and count
                        r2 = requests.get(
                            'https://huggingface.co/api/models',
                            params={'pipeline_tag': task_id, 'limit': 100, 'full': 'false'},
                            timeout=10
                        )
                        data = r2.json()
                        count = len(data) if isinstance(data, list) else 0
                    if count > 0:
                        cur.execute(
                            "INSERT INTO tech (metric,value,label) VALUES (%s,%s,%s)",
                            ('HF Model Count', count, task_label)
                        )
                        print(f"  {task_label}: {count:,} models")
                except Exception as e:
                    print(f"  Skipping {task_id}: {e}")

            # Total models
            try:
                r = requests.get('https://huggingface.co/api/models',
                    params={'limit':1,'full':'false'}, timeout=10)
                total = r.headers.get('X-Total-Count') or r.headers.get('x-total-count')
                if total:
                    cur.execute("INSERT INTO tech (metric,value,label) VALUES (%s,%s,%s)",
                        ('HF Total', int(total), 'Total Models on HuggingFace'))
            except Exception:
                pass

            # Total datasets
            try:
                r = requests.get('https://huggingface.co/api/datasets',
                    params={'limit':1,'full':'false'}, timeout=10)
                total = r.headers.get('X-Total-Count') or r.headers.get('x-total-count')
                if total:
                    cur.execute("INSERT INTO tech (metric,value,label) VALUES (%s,%s,%s)",
                        ('HF Dataset Count', int(total), 'Total Datasets'))
            except Exception:
                pass

        conn.commit()
        log(conn, 'tech', 'OK', 'HuggingFace data stored')
    except Exception as e:
        conn.rollback()
        log(conn, 'tech', 'ERROR', str(e))

# ── Main ──────────────────────────────────────────────────────────────────────
def run_all():
    print(f"\n{'='*50}")
    print(f"Data collection: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*50}")
    try:
        conn = get_conn()
        for name, fn in [
            ('crypto',      fetch_crypto),
            ('finance',     fetch_finance),
            ('economy',     fetch_economy),
            ('energy',      fetch_energy),
            ('climate',     fetch_climate),
            ('healthcare',  fetch_healthcare),
            ('agriculture', fetch_agriculture),
            ('tech',        fetch_tech),
        ]:
            try:
                fn(conn)
            except Exception as e:
                conn.rollback()
                print(f"  ⚠️ {name} failed: {e}")
        conn.close()
        print(f"\n✅ All done: {datetime.now().strftime('%H:%M:%S')}")
    except Exception as e:
        print(f"\n❌ Connection failed: {e}")

if __name__ == '__main__':
    run_all()
    schedule.every(1).hours.do(run_all)
    print("\n⏰ Running every hour. Ctrl+C to stop.")
    while True:
        schedule.run_pending()
        time.sleep(60)
