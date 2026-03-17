import psycopg2 
DB_URL = "postgresql://neondb_owner:npg_8MxHJOAebwX7@ep-winter-leaf-a75qkrmk-pooler.ap-southeast-2.aws.neon.tech/neondb?sslmode=require" 
conn = psycopg2.connect(DB_URL) 
cur = conn.cursor() 
cur.execute("SELECT table_name FROM information_schema.tables WHERE table_schema='public'") 
print('Tables:', cur.fetchall()) 
conn.close() 
