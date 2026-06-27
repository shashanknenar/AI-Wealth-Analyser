import os
from kiteconnect import KiteConnect

api_key = "r0sh9xa8b0m9xz6z"
token_file = "zerodha_token.txt"

try:
    with open(token_file, "r") as f:
        access_token = f.read().strip()
        
    kite = KiteConnect(api_key=api_key)
    kite.set_access_token(access_token)
    
    holdings = kite.holdings()
    
    print(f"\n--- ZERODHA HOLDINGS DIAGNOSTIC ---")
    print(f"Total items in portfolio: {len(holdings)}\n")
    
    for item in holdings:
        print(f"Symbol: {item.get('tradingsymbol')} | Exchange: {item.get('exchange')} | Quantity: {item.get('quantity')}")
        
except Exception as e:
    print(f"Error: {e}")