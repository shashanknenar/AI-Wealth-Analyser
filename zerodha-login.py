# zerodha_login.py
from kiteconnect import KiteConnect

# --- PASTE YOUR KEYS HERE ---
api_key = "r0sh9xa8b0m9xz6z"
api_secret = "ykk4yteq18zkxxp3vwre5rj9vday8dnt"
# ----------------------------

kite = KiteConnect(api_key=api_key)

print("1. Click this URL to log in to Zerodha:")
print(kite.login_url())

# After logging in, the browser will redirect you to http://127.0.0.1/?request_token=XXXXX
print("\n2. Look at the URL bar in your browser.")
request_token = input("3. Paste ONLY the request_token here: ")

data = kite.generate_session(request_token, api_secret)
access_token = data["access_token"]

with open("zerodha_token.txt", "w") as f:
    f.write(access_token)

print("\nAuthentication successful! Token saved for the day.")