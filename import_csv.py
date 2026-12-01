import csv, sqlite3

con = sqlite3.connect("users.db")
con.execute("""CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL UNIQUE)""")

with open("users.csv", newline = "", encoding="utf-8") as f:
    rows = [(r["name"].strip(), r["email"].strip().lower()) for r in csv.DictReader(f)]

before = con.total_changes
con.executemany("INSERT OR IGNORE INTO users(name,email) VALUES(?,?)", rows)
con.commit()
print(f"Inserted {con.total_changes - before} of {len(rows)} rows (duplicates skipped)")
con.close()
