
import sqlite3
import os
db_path = 'ai_growth_os.db'
print(f"Checking DB at: {os.path.abspath(db_path)}")
conn = sqlite3.connect(db_path)
cursor = conn.cursor()
try:
    cursor.execute("SELECT count(*) FROM leads")
    print(f"Leads count: {cursor.fetchone()[0]}")
except Exception as e:
    print(f"Error querying leads: {e}")
conn.close()
