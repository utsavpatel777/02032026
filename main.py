import os
import time
import hmac
import hashlib
import requests
import asyncio
import json
import websockets
from fastapi import FastAPI, WebSocket
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("BINANCE_API_KEY")
SECRET_KEY = os.getenv("BINANCE_SECRET_KEY")

BASE_URL = "https://api.binance.com"

app = FastAPI()

# 🔹 Get historical candles
@app.get("/history/{symbol}")
def get_history(symbol: str):
    url = f"{BASE_URL}/api/v3/klines"
    params = {
        "symbol": symbol.upper(),
        "interval": "1m",
        "limit": 100
    }

    response = requests.get(url, params=params)
    data = response.json()

    candles = []
    for k in data:
        candles.append({
            "time": k[0] // 1000,
            "open": float(k[1]),
            "high": float(k[2]),
            "low": float(k[3]),
            "close": float(k[4])
        })

    return candles


# 🔹 WebSocket for real-time updates
@app.websocket("/ws/{symbol}")
async def websocket_endpoint(websocket: WebSocket, symbol: str):
    await websocket.accept()

    binance_ws = f"wss://stream.binance.com:9443/ws/{symbol.lower()}@kline_1m"

    async with websockets.connect(binance_ws) as ws:
        while True:
            msg = await ws.recv()
            data = json.loads(msg)
            k = data["k"]

            await websocket.send_json({
                "time": k["t"] // 1000,
                "open": float(k["o"]),
                "high": float(k["h"]),
                "low": float(k["l"]),
                "close": float(k["c"])
            })