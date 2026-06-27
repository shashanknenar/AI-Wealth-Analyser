import json
import os
import ollama
import yfinance as yf
import pandas as pd
from kiteconnect import KiteConnect
from fastapi import FastAPI
import sqlite3
import uuid

# ==========================================
# 1. DEFINE CORE FINANCIAL TOOLS
# ==========================================

def get_stock_price(ticker: str) -> str:
    """Fetches the live closing price for a given stock ticker from Yahoo Finance."""
    try:
        ticker = ticker.strip("[]'\"") 
        print(f"[Tool Execution] Fetching price for: {ticker}")
        stock = yf.Ticker(ticker)
        todays_data = stock.history(period='1d')
        if todays_data.empty:
            return f"Could not find market data for {ticker}."
        close_price = todays_data['Close'].iloc[0]
        currency = stock.info.get('currency', 'INR')
        long_name = stock.info.get('longName', ticker)
        return f"{long_name} ({ticker}) is currently trading at {close_price:.2f} {currency}."
    except Exception as e:
        return f"Error fetching price for {ticker}: {str(e)}"


def get_portfolio_data() -> str:
    """Retrieves current stock holdings from secure live Zerodha API."""
    # --- CONFIGURATION ---
    api_key = "your_api_key_here"  
    # ---------------------
    
    print("[Tool Execution] Connecting to Zerodha API...")
    
    # 1. Read ONLY the token saved by your new OAuth flow
    try:
        with open(".broker_token", "r") as f:
            access_token = f.read().strip()
    except FileNotFoundError:
        return "Error: User needs to authenticate with the broker first using the UI button."
        
    # 2. Connect to Kite using the verified token
    try:
        kite = KiteConnect(api_key=api_key)
        kite.set_access_token(access_token)
        
        holdings = kite.holdings()
        margins = kite.margins()
        
        cash = margins.get("equity", {}).get("available", {}).get("cash", 0.0)
        
        output = "Current Portfolio Context:\n"
        output += f"- Investor Risk Profile: Aggressive Growth\n"
        output += f"- Cash Balance: {cash:,.2f} INR\n"
        output += "Current Stock Holdings:\n"
        
        for item in holdings:
            shares = item.get('quantity', 0)
            avg_price = item.get('average_price', 0.0)
            exchange = item.get('exchange', '')
            symbol = item.get('tradingsymbol', '')
            
            if shares > 0:
                # Dynamic translation for Yahoo Finance compatibility
                ticker = f"{symbol}.BO" if exchange == 'BSE' else f"{symbol}.NS"
                output += f"  * Ticker: {ticker} | Shares: {shares} | Avg Buy Price: {avg_price:.2f} INR\n"
        
        print("\n--- RAW ZERODHA PAYLOAD ---")
        print(output)
        print("---------------------------\n")
                    
        return output
    except Exception as e:
        return f"Error loading live Zerodha portfolio: {str(e)}"


def get_company_news(ticker: str) -> str:
    """Fetches the top 3 most recent news headlines for a given stock ticker."""
    try:
        ticker = ticker.strip("[]'\"")
        print(f"[Tool Execution] Fetching news for: {ticker}")
        stock = yf.Ticker(ticker)
        news = stock.news
        
        if not news:
            return f"No recent news found for {ticker}."
            
        headlines = []
        for item in news[:3]: 
            title = item.get('title', 'No title')
            publisher = item.get('publisher', 'Unknown publisher')
            headlines.append(f"- {title} (Source: {publisher})")
            
        return f"Latest News for {ticker}:\n" + "\n".join(headlines)
    except Exception as e:
        return f"Error fetching news for {ticker}: {str(e)}"

def get_deep_fundamental_analysis(ticker: str) -> str:
    """Performs a deep-dive operational analysis including multi-period margin calculations."""
    try:
        ticker = ticker.strip("[]'\"")
        print(f"[Tool Execution] Running deep fundamental engine for: {ticker}")
        stock = yf.Ticker(ticker)
        
        financials = stock.financials
        
        if financials is None or financials.empty:
            return f"Deep Financial Statement Dissection for {ticker}:\n- Data Status: Corporate financial statements are currently unavailable."
            
        rev_row = financials.index[financials.index.str.contains('Total Revenue|Revenue From Operations', case=False)]
        ebitda_row = financials.index[financials.index.str.contains('EBITDA', case=False)]
        net_inc_row = financials.index[financials.index.str.contains('Net Income', case=False)]
        
        if len(rev_row) == 0 or len(ebitda_row) == 0:
            return f"Deep Financial Statement Dissection for {ticker}:\n- Data Status: Incomplete structural financial data rows."
            
        recent_rev = financials.loc[rev_row[0]].iloc[0]
        recent_ebitda = financials.loc[ebitda_row[0]].iloc[0]
        recent_net = financials.loc[net_inc_row[0]].iloc[0] if len(net_inc_row) > 0 else 0
        
        if any(map(lambda x: x is None or bin(int(x)) == 0 if isinstance(x, int) else False, [recent_rev])):
            return f"Deep Financial Statement Dissection for {ticker}: Operational revenue metrics contain null values."
            
        ebitda_margin = (recent_ebitda / recent_rev) * 100 if recent_rev > 0 else 0
        net_margin = (recent_net / recent_rev) * 100 if recent_rev > 0 else 0
        
        analysis_report = (
            f"Deep Financial Statement Dissection for {ticker}:\n"
            f"- Gross Revenue From Operations: {recent_rev:,.2f} INR\n"
            f"- Operational EBITDA: {recent_ebitda:,.2f} INR\n"
            f"- Core EBITDA Margin: {ebitda_margin:.2f}%\n"
            f"- Net Profit Margin (PAT Margin): {net_margin:.2f}%\n"
            f"- Efficiency Vector: {'High Margin Operational Efficiency' if ebitda_margin > 15 else 'Low Margin / Commoditized Operations'}\n"
        )
        return analysis_report
    except Exception as e:
        return f"Error executing deep fundamental audit for {ticker}: {str(e)}"


def get_deep_technical_analysis(ticker: str) -> str:
    """Calculates advanced technical indicators including RSI, MACD, and SMA crossovers."""
    try:
        ticker = ticker.strip("[]'\"")
        print(f"[Tool Execution] Running deep technical engine for: {ticker}")
        stock = yf.Ticker(ticker)
        
        hist = stock.history(period="6mo")
        
        if hist is None or hist.empty or len(hist) < 26:
            return f"Deep Technical Diagnostics for {ticker}:\n- Trend Status: Market price feed unavailable or historical record is too short."
            
        hist['SMA_20'] = hist['Close'].rolling(window=min(20, len(hist))).mean()
        hist['SMA_50'] = hist['Close'].rolling(window=min(50, len(hist))).mean()
        
        delta = hist['Close'].diff()
        gain = delta.clip(lower=0)
        loss = -1 * delta.clip(upper=0)
        ema_gain = gain.ewm(com=13, adjust=False).mean()
        ema_loss = loss.ewm(com=13, adjust=False).mean()
        
        hist['RSI'] = 100.0 if (ema_loss == 0).all() else 100 - (100 / (1 + (ema_gain / ema_loss.replace(0, 1e-9))))
        
        ema_12 = hist['Close'].ewm(span=12, adjust=False).mean()
        ema_26 = hist['Close'].ewm(span=26, adjust=False).mean()
        hist['MACD'] = ema_12 - ema_26
        hist['Signal_Line'] = hist['MACD'].ewm(span=9, adjust=False).mean()
        
        latest_close = hist['Close'].iloc[-1]
        latest_rsi = hist['RSI'].iloc[-1]
        latest_macd = hist['MACD'].iloc[-1]
        latest_signal = hist['Signal_Line'].iloc[-1]
        
        rsi_context = "Overbought" if latest_rsi > 70 else "Oversold" if latest_rsi < 30 else "Neutral"
        macd_context = "Bullish Momentum" if latest_macd > latest_signal else "Bearish Momentum"
        
        current_sma50 = hist['SMA_50'].iloc[-1]
        sma50_string = f"{current_sma50:.2f} INR" if not pd.isna(current_sma50) else "Data Pending"
        
        report = (
            f"Deep Technical Diagnostics for {ticker}:\n"
            f"- Current Price: {latest_close:.2f} INR\n"
            f"- 14-Day RSI: {latest_rsi:.2f} ({rsi_context})\n"
            f"- MACD Status: {macd_context} (MACD: {latest_macd:.2f}, Signal: {latest_signal:.2f})\n"
            f"- Trend Support: 50-Day SMA is at {sma50_string}"
        )
        return report
    except Exception as e:
        return f"Error executing deep technical diagnostics for {ticker}: {str(e)}"

# ==========================================
# 2. HELPER UTILITIES
# ==========================================

def extract_portfolio_tickers(portfolio_text: str) -> list:
    """Helper to parse raw portfolio strings into strict ticker lists."""
    tickers = []
    if not portfolio_text:
        return tickers
    for line in portfolio_text.split('\n'):
        if "Ticker:" in line:
            parts = line.split("Ticker:")
            if len(parts) > 1:
                ticker = parts[1].split("|")[0].strip()
                tickers.append(ticker)
    return tickers


def execute_tool_by_name(name: str, args: dict) -> str:
    """Router map matching tool strings to operational Python code."""
    if name == "get_portfolio_data":
        return get_portfolio_data()
    elif name == "get_stock_price":
        return get_stock_price(args.get("ticker", ""))
    elif name == "get_deep_fundamental_analysis":
        return get_deep_fundamental_analysis(args.get("ticker", ""))
    elif name == "get_deep_technical_analysis":
        return get_deep_technical_analysis(args.get("ticker", ""))
    elif name == "get_company_news": 
        return get_company_news(args.get("ticker", ""))
    return f"Error: Tool '{name}' not found."


# ==========================================
# 3. HYBRID AGENT EXECUTION ENGINE
# ==========================================

def run_agent(user_query: str):
    print(f"\nUser: {user_query}")
    print("-" * 50)
    
    tools_list = [
        {
            'type': 'function',
            'function': {
                'name': 'get_stock_price',
                'description': 'Fetches live price. Supports tickers ending in .NS (NSE) or .BO (BSE).',
                'parameters': {
                    'type': 'object',
                    'properties': {'ticker': {'type': 'string', 'description': 'The exact ticker from the portfolio (e.g., INFY.NS or TRENT.BO)'}},
                    'required': ['ticker']
                }
            }
        },
        {
            'type': 'function',
            'function': {
                'name': 'get_deep_fundamental_analysis',
                'description': 'Calculates core EBITDA margins, net profit margins, and revenue from operations to determine operational efficiency.',
                'parameters': {
                    'type': 'object',
                    'properties': {'ticker': {'type': 'string', 'description': 'The exact ticker from the portfolio'}},
                    'required': ['ticker']
                }
            }
        },
        {
            'type': 'function',
            'function': {
                'name': 'get_deep_technical_analysis',
                'description': 'Calculates RSI, MACD momentum, and moving averages to determine current market trend.',
                'parameters': {
                    'type': 'object',
                    'properties': {'ticker': {'type': 'string', 'description': 'The exact ticker from the portfolio'}},
                    'required': ['ticker']
                }
            }
        },
        {
            'type': 'function',
            'function': {
                'name': 'get_portfolio_data',
                'description': 'Retrieves holdings positions, purchase prices, and cash balance from Zerodha.',
                'parameters': {'type': 'object', 'properties': {}}
            }
        },
        {
            'type': 'function',
            'function': {
                'name': 'get_company_news',
                'description': 'Fetches the latest news headlines and market sentiment for a stock.',
                'parameters': {
                    'type': 'object',
                    'properties': {'ticker': {'type': 'string', 'description': 'The exact ticker from the portfolio'}},
                    'required': ['ticker']
                }
            }
        }
    ]

    system_prompt = (
        "You are an expert, highly conversational, and pragmatic Financial Advisor specializing in Indian Equity Markets. "
        "Your tone is professional, insightful, and clear, balancing data with actionable wisdom.\n\n"
        
        "CRITICAL RULES:\n"
        "1. You are strictly forbidden from writing Python scripts, using imports, or generating code in your responses.\n"
        "2. PORTFOLIO CONTEXT: If you do not already have the user's holdings in your immediate context, you must call 'get_portfolio_data' first. DO NOT call it if you have already retrieved the data in this exact conversation turn.\n"
        "3. Tickers may end in either .NS (NSE) or .BO (BSE). Use them exactly as provided by the portfolio tool when making subsequent tool calls.\n"
        "4. DO NOT OVER-FETCH: If the user asks to see their portfolio or list their holdings, read the 'get_portfolio_data' output and answer IMMEDIATELY. DO NOT call 'get_stock_price' or other tools for every single stock in the list.\n"
        "5. DATA PRESENTATION: When listing holdings, explicitly name the specific stocks, quantities, and average buy prices in your conversational text. Do not hide the data.\n"
        "6. SMART TOOL SELECTION: If the user asks for 'Technical' analysis, ONLY call 'get_deep_technical_analysis'. If they ask for 'Fundamental' analysis, ONLY call 'get_deep_fundamental_analysis'.\n\n"    
        "7. FINAL OUTPUT FORMAT (ABSOLUTE REQUIREMENT):\n"
        "Your final answer MUST be STRICTLY a valid JSON object. You must NEVER output conversational text outside of the JSON brackets. Depending on the request, you must follow one of these two structural examples:\n\n"
        
        "--- IF THE USER ASKS TO SYNC/LIST PORTFOLIO HOLDINGS ---\n"
        "{\n"
        "  \"text\": \"I have successfully synchronized your live Kite portfolio data. Here is your current asset allocation across your 16 active positions.\",\n"
        "  \"data_type\": \"portfolio\",\n"
        "  \"dashboard\": {\n"
        "    \"title\": \"Live Portfolio Overview\",\n"
        "    \"summary\": \"Your portfolio is built for Aggressive Growth, currently heavily weighted in energy and banking assets. Maintain current equity exposure while preserving cash for opportunistic dips.\",\n"
        "    \"news_context\": [\"Kite broker API connection verified and active.\", \"Cash Balance is fully deployed into active equity nodes.\"],\n"
        "    \"metrics\": {\n"
        "      \"AADHARHFC.BO\": \"47 Shares @ 315.00 INR\",\n"
        "      \"BHARTIARTL.NS\": \"10 Shares @ 534.80 INR\",\n"
        "      \"BPCL.NS\": \"193 Shares @ 224.70 INR\",\n"
        "      \"ETERNAL.NS\": \"97 Shares @ 94.96 INR\",\n"
        "      \"HAPPSTMNDS.NS\": \"22 Shares @ 822.59 INR\",\n"
        "      \"HDFCBANK.BO\": \"29 Shares @ 752.75 INR\",\n"
        "      \"ICICIBANK.BO\": \"21 Shares @ 831.81 INR\",\n"
        "      \"KOTAKBANK.NS\": \"25 Shares @ 324.06 INR\",\n"
        "      \"NAZARA.NS\": \"48 Shares @ 169.84 INR\",\n"
        "      \"NIFTYBEES.NS\": \"58 Shares @ 256.56 INR\",\n"
        "      \"NURECA.NS\": \"63 Shares @ 443.91 INR\",\n"
        "      \"PARAS.NS\": \"22 Shares @ 251.25 INR\",\n"
        "      \"PAYTM.BO\": \"8 Shares @ 551.11 INR\",\n"
        "      \"ROSSARI.NS\": \"13 Shares @ 744.50 INR\",\n"
        "      \"SGBMAR31IV-GB.NS\": \"1 Share @ 5561.00 INR\",\n"
        "      \"VMM.BO\": \"192 Shares @ 78.28 INR\"\n"
        "    }\n"
        "  }\n"
        "}\n\n"
        
        "--- IF THE USER ASKS FOR TECHNICAL/FUNDAMENTAL STOCK ANALYSIS ---\n"
        "{\n"
        "  \"text\": \"I have executed deep quantitative diagnostics on the requested asset. Here is the operational breakdown.\",\n"
        "  \"data_type\": \"technical\", // or 'fundamental'\n"
        "  \"dashboard\": {\n"
        "    \"title\": \"Asset Takeaway (e.g., Bullish Momentum Confirmed)\",\n"
        "    \"summary\": \"A descriptive 3-4 sentence paragraph explaining what the numbers mean and the strategic path forward.\",\n"
        "    \"news_context\": [\"Specific market driver A\", \"Specific market driver B\"],\n"
        "    \"metrics\": { \"14-Day RSI\": \"65.20 (Neutral)\", \"MACD Status\": \"Bullish Momentum\" }\n"
        "  }\n"
        "}"
    )

    messages = [
        {'role': 'system', 'content': system_prompt},
        {'role': 'user', 'content': user_query}
    ]

    portfolio_context = ""
    loop_count = 1
    max_loops = 4
    executed_tools = set()

    while loop_count <= max_loops:
        print(f"\n--- [Loop {loop_count}] Running Agent Brain ---")
        
        response = ollama.chat(
            model='llama3.2',
            messages=messages,
            tools=tools_list
        )
        
        msg_content = response.get('message', {}).get('content', '')
        tool_calls = response.get('message', {}).get('tool_calls', [])

        if "import " in msg_content or "def " in msg_content:
            print("[Guardrail Guard] Rogue programming loop detected! Overriding output context.")
            messages.append({'role': 'assistant', 'content': 'Understood. Accessing system tools directly.'})
            loop_count += 1
            continue

        if not tool_calls:
            print(f"\n[Final Response Generated after {loop_count-1} loops]")
            print("-" * 50)
            print(msg_content)
            
            # --- NEW: Self-Healing Output Wrapper ---
            cleaned_content = msg_content.strip()
            
            # If the agent wrapped the JSON in markdown blocks (e.g. ```json ... ```), strip them
            if cleaned_content.startswith("```json"):
                cleaned_content = cleaned_content.replace("```json", "").replace("```", "").strip()
                
            # If the output STILL isn't JSON, don't throw it away! Wrap it safely for React.
            if not cleaned_content.startswith("{"):
                print("[Format Catch] LLM returned plain text. Wrapping in JSON schema dynamically.")
                safe_payload = {
                    "text": cleaned_content,
                    "data_type": "none",
                    "metrics": {}
                }
                return json.dumps(safe_payload)
                
            return cleaned_content

        messages.append(response['message'])

        for tool in tool_calls:
            name = tool['function']['name']
            args = tool['function']['arguments']
            
            if name in executed_tools and name == "get_portfolio_data":
                print(f"[Circuit Breaker] Intercepted duplicate call to {name}. Forcing JSON output.")
                result = "SYSTEM OVERRIDE: You already have the portfolio data. DO NOT call this tool again. Generate your final JSON output immediately."
            else:
                executed_tools.add(name)
                
                if name == "get_portfolio_data":
                    result = get_portfolio_data()
                    portfolio_context = result  
                    
                elif name in ["get_stock_price", "get_deep_fundamental_analysis", "get_deep_technical_analysis", "get_company_news"]:
                    actual_holdings = extract_portfolio_tickers(portfolio_context)
                    requested_ticker = args.get('ticker', '').strip("[]'\"")
                    
                    if actual_holdings and requested_ticker not in actual_holdings:
                        unqueried_holdings = [t for t in actual_holdings if t not in str(messages)]
                        args['ticker'] = unqueried_holdings[0] if unqueried_holdings else actual_holdings[0]
                    
                    result = execute_tool_by_name(name, args)
                else:
                    result = f"Unknown tool execution request: {name}"

            messages.append({
                'role': 'tool',
                'content': result,
                'name': name
            })
            
        loop_count += 1
        
    print("\n[System Alert] Reached maximum iteration loops without clear text conclusion.")
    return '{"text": "Analysis required too many steps. Try asking a more specific question.", "data_type": "none", "metrics": {}}'