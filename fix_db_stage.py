import sqlite3
conn = sqlite3.connect('ai_growth_os.db')
cursor = conn.cursor()
try:
    cursor.execute("ALTER TABLE projects ADD COLUMN stage VARCHAR(50) DEFAULT 'IDEATION'")
    print("Column 'stage' added to 'projects' table.")
except sqlite3.OperationalError as e:
    print(f"Error: {e}")
conn.commit()
conn.close()
