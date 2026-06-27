from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from fastapi.responses import RedirectResponse
from kiteconnect import KiteConnect
import sqlite3
import os
from agent import run_agent

# 1. DEFINE APP ONCE
app = FastAPI(title="Local Financial Agent API")

# 2. APPLY CORS TO THE SINGLE INSTANCE
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 3. INITIALIZE DB IMMEDIATELY
def init_db():
    conn = sqlite3.connect('artha.db')
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS sessions (
                        id TEXT PRIMARY KEY, title TEXT, timestamp DATETIME DEFAULT CURRENT_TIMESTAMP)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS messages (
                        id INTEGER PRIMARY KEY AUTOINCREMENT, session_id TEXT, sender TEXT, text TEXT, 
                        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY(session_id) REFERENCES sessions(id))''')
    conn.commit()
    conn.close()

init_db()

# --- ROUTES (All attached to the one 'app' instance) ---

API_KEY = "r0sh9xa8b0m9xz6z"
API_SECRET = "ykk4yteq18zkxxp3vwre5rj9vday8dnt"

@app.get("/api/auth/login")
def broker_login():
    return RedirectResponse(url=f"https://kite.trade/connect/login?v=3&api_key={API_KEY}")

@app.get("/api/auth/callback")
def broker_callback(request_token: str):
    kite = KiteConnect(api_key=API_KEY)
    try:
        data = kite.generate_session(request_token, api_secret=API_SECRET)
        with open(".broker_token", "w") as f:
            f.write(data["access_token"])
        return RedirectResponse(url="http://localhost:5173/?auth=success")
    except Exception as e:
        return {"error": str(e)}

@app.get("/api/sessions")
def get_sessions():
    conn = sqlite3.connect('artha.db')
    cursor = conn.cursor()
    cursor.execute("SELECT id, title FROM sessions ORDER BY timestamp DESC")
    sessions = [{"id": row[0], "title": row[1]} for row in cursor.fetchall()]
    conn.close()
    return {"sessions": sessions}

@app.post("/api/save_message")
async def save_message(data: dict):
    session_id = data.get("session_id")
    sender = data.get("sender")
    text = data.get("text")
    conn = sqlite3.connect('artha.db')
    cursor = conn.cursor()
    cursor.execute("INSERT OR IGNORE INTO sessions (id, title) VALUES (?, ?)", 
                   (session_id, "Analysis " + session_id[:8]))
    cursor.execute("INSERT INTO messages (session_id, sender, text) VALUES (?, ?, ?)", 
                   (session_id, sender, text))
    conn.commit()
    conn.close()
    return {"status": "success"}

@app.get("/api/messages/{session_id}")
async def get_messages(session_id: str):
    conn = sqlite3.connect('artha.db')
    cursor = conn.cursor()
    cursor.execute("SELECT sender, text, timestamp FROM messages WHERE session_id = ? ORDER BY timestamp ASC", (session_id,))
    messages = [{"sender": row[0], "text": row[1], "timestamp": row[2]} for row in cursor.fetchall()]
    conn.close()
    return {"messages": messages}

class QueryRequest(BaseModel):
    query: str

@app.post("/api/chat")
def chat_with_agent(request: QueryRequest):
    final_advice = run_agent(request.query)
    return {"reply": final_advice}