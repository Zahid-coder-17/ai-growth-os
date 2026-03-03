import sqlite3
conn = sqlite3.connect('ai_growth_os.db')
cursor = conn.cursor()
cursor.execute("SELECT sql FROM sqlite_master WHERE name='users'")
print(cursor.fetchone()[0])
conn.close()
