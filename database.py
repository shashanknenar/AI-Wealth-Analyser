import sqlite3

def init_db():
    # Connect to (or create) the database file
    conn = sqlite3.connect('artha.db')
    cursor = conn.cursor()
    
    # Create the sessions table
    cursor.execute('''CREATE TABLE IF NOT EXISTS sessions (
                        id TEXT PRIMARY KEY, 
                        title TEXT, 
                        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP)''')
    
    # Create the messages table
    cursor.execute('''CREATE TABLE IF NOT EXISTS messages (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        session_id TEXT,
                        sender TEXT,
                        text TEXT,
                        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY(session_id) REFERENCES sessions(id))''')
    
    # Pre-populate a test session if empty so your Sidebar has something to show
    cursor.execute("SELECT count(*) FROM sessions")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO sessions (id, title) VALUES ('hdfc', 'HDFCBANK.NS Deep Dive')")
        cursor.execute("INSERT INTO messages (session_id, sender, text) VALUES ('hdfc', 'agent', '{\"text\": \"Archived session loaded.\"}')")
    
    conn.commit()
    conn.close()
    print("Database initialized successfully.")

if __name__ == "__main__":
    init_db()