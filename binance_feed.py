"""
Binance Price Feed - Real-time ETH SPOT price via WebSocket
SPOT ETHUSDC (matching Lighter's USDC)

Usage:
    from binance_feed import BinanceFeed
    
    feed = BinanceFeed()
    await feed.connect()
    
    # Access latest price
    price = feed.price  # {'bid': 3140.5, 'ask': 3140.6, 'mid': 3140.55}
"""

import asyncio
import json
import websockets
from typing import Optional, Dict
from dataclasses import dataclass
import time


@dataclass
class Price:
    bid: float
    ask: float
    timestamp: float
    
    @property
    def mid(self) -> float:
        return (self.bid + self.ask) / 2
    
    @property
    def spread(self) -> float:
        return self.ask - self.bid
    
    @property
    def age_ms(self) -> float:
        return (time.time() - self.timestamp) * 1000


class BinanceFeed:
    """Real-time Binance ETH SPOT price feed"""
    
    # SPOT WebSocket - ETHUSDC
    WS_URL = "wss://stream.binance.com:9443/ws/ethusdc@bookTicker"
    
    def __init__(self):
        self.price: Optional[Price] = None
        self.connected = False
        self._ws = None
        self._running = False
        
    async def connect(self):
        """Connect and start receiving prices"""
        self._running = True
        
        while self._running:
            try:
                async with websockets.connect(
                    self.WS_URL,
                    ping_interval=20,
                    ping_timeout=10,
                    close_timeout=5
                ) as ws:
                    self._ws = ws
                    self.connected = True
                    print("✅ Binance SPOT connected")
                    
                    async for message in ws:
                        if not self._running:
                            break
                        await self._handle_message(message)
                        
            except Exception as e:
                print(f"⚠️ Binance WS error: {e}")
                self.connected = False
                if self._running:
                    await asyncio.sleep(2)  # Reconnect delay
                    
    async def _handle_message(self, message: str):
        """Parse bookTicker message"""
        try:
            data = json.loads(message)
            
            self.price = Price(
                bid=float(data["b"]),
                ask=float(data["a"]),
                timestamp=time.time()
            )
            
        except Exception as e:
            print(f"Parse error: {e}")
            
    def stop(self):
        """Stop the feed"""
        self._running = False
        
    def is_fresh(self, max_age_ms: float = 500) -> bool:
        """Check if price is fresh enough"""
        if self.price is None:
            return False
        return self.price.age_ms < max_age_ms


# Quick test
if __name__ == "__main__":
    async def test():
        feed = BinanceFeed()
        
        # Run feed in background
        feed_task = asyncio.create_task(feed.connect())
        
        # Wait for connection
        await asyncio.sleep(2)
        
        # Print prices for 10 seconds
        for _ in range(20):
            if feed.price:
                print(f"Bid: {feed.price.bid} | Ask: {feed.price.ask} | Mid: {feed.price.mid:.2f} | Age: {feed.price.age_ms:.0f}ms")
            await asyncio.sleep(0.5)
            
        feed.stop()
        
    asyncio.run(test())