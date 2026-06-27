# zerodha_login.py
from kiteconnect import KiteConnect

# --- PASTE YOUR KEYS HERE ---
api_key = "your_api_key_here"  # Replace with your actual API key
api_secret = "your_api_secret_here"  # Replace with your actual API secret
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