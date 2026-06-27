# AI Wealth Analyser 🚀

AI Wealth Analyser is a full-stack local financial intelligence agent. It combines real-time brokerage integration (Zerodha/Kite) with an autonomous AI core to provide fundamental, technical, and portfolio diagnostics.

## 🏗️ Architecture
- **Backend:** FastAPI (Python) with SQLite persistence.
- **Frontend:** React (Vite) with a dynamic dashboard interface.
- **Agent:** Autonomous logic loop designed to parse financial queries, interact with tools, and maintain session context.
- **Data:** SQLite-based storage for chat history and session management.

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- Node.js (v18+)
- Zerodha Kite API Key & Secret

### 1. Setup Backend
1. Clone the repository: `git clone https://github.com/shashanknenar/AI-Wealth-Analyser.git`
2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
Install dependencies:

Bash
pip install fastapi uvicorn kiteconnect pydantic
Start the server:

Bash
uvicorn server:app --reload
2. Setup Frontend
Navigate to the frontend directory and install dependencies:

Bash
npm install
Start the development server:

Bash
npm run dev
🔑 Configuration
Create a .env file or update the API_KEY and API_SECRET in server.py with your credentials from the Kite Developer Portal.

💡 Key Features
Brokerage Sync: Authenticate seamlessly via Kite Connect to fetch live holdings.

Stateful Sessions: Automatic saving of chat history using SQLite.

Autonomous Agent: Executes complex financial queries by converting natural language into actionable diagnostics.

Dynamic Dashboard: Real-time visualization of technical indicators (RSI, MACD) and fundamental metrics (ROE, Debt).

🛠️ Development Roadmap
[x] Core Agent Logic & API Setup

[x] SQLite Message Persistence

[ ] Advanced Portfolio Visualization

[ ] Multi-Broker Support


---

### Tips for your Repository:
1.  **Add a `.gitignore` file:** Since you are using a virtual environment and a database, you should ignore those so you don't push them to GitHub. Create a file named `.gitignore` and add these lines:
    ```text
    venv/
    __pycache__/
    .DS_Store
    *.db
    .broker_token
    node_modules/
    dist/
    ```
2.  **Commit the README:** 
    ```bash
    git add README.md .gitignore
    git commit -m "Added documentation and gitignore"
    git push origin main
    ```