import sqlite3
conn = sqlite3.connect('ai_growth_os.db')
cursor = conn.cursor()
cursor.execute('PRAGMA table_info(workspaces)')
cols = cursor.fetchall()
for col in cols:
    print(f"WS_COL: {col}")
conn.close()
