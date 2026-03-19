import sqlite3
import os

db_path = r"C:\Lecture_digest\data\lectures.db"

if not os.path.exists(db_path):
    print("❌ Database file does NOT exist at:", db_path)
    print("➡️ Run your Streamlit app once to auto-create a new DB.")
    exit()

print("✔️ Database found at:", db_path)

conn = sqlite3.connect(db_path)
cur = conn.cursor()

try:
    cur.execute("PRAGMA table_info(lectures);")
    columns = cur.fetchall()

    print("\n📌 Columns in 'lectures' table:")
    print("--------------------------------")
    for col in columns:
        # col format → (cid, name, type, notnull, dflt_value, pk)
        print(f"• {col[1]} ({col[2]})")

except Exception as e:
    print("\n❌ ERROR reading schema:", e)

finally:
    conn.close()
