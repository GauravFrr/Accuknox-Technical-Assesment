import sqlite3, requests

URL = "https://openlibrary.org/search.json"

def fetch_books(query="python", limit=20):
    r = requests.get(URL, params={"q": query, "limit" :limit}, timeout = 10 )
    #If server sent 404 or 500 error program throw exception here
    # If We won't write this program will assume wrong response to data and will proceed further so it is important
    r.raise_for_status()
    
    return [
        (d.get("title"), (d.get("author_name") or ["Unknown"])[0], d.get("first_publish_year"))
        for d in r.json()["docs"]
    ]

def main():
    con = sqlite3.connect("books.db")
    con.execute("""CREATE TABLE IF NOT EXISTS books(
    id INTEGER PRIMARY KEY, title TEXT, author TEXT, year INTEGER, UNIQUE(title, author))""")

    con.executemany("INSERT OR IGNORE INTO books (title, author, year) VALUES(?,?,?)", fetch_books())
    con.commit()
    for row in con.execute("SELECT title, author, year FROM books ORDER BY year"):
        print(row)
    con.close()

if __name__ == "__main__":
    main()