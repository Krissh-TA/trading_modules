import asyncio
from binance_connector import binance_connector


async def get_orderbook(symbol: str, limit: int = 20):
    client = await binance_connector()
    book = await client.futures_order_book(symbol=symbol, limit=limit)
    await client.close_connection()
    
    asks = [(float(p), float(q)) for p, q in book['asks']]
    bids = [(float(p), float(q)) for p, q in book['bids']]
    
    return {
        "asks": asks,
        "bids": bids,
        "best_ask": asks[0] if asks else None,
        "best_bid": bids[0] if bids else None,
        "spread": asks[0][0] - bids[0][0] if asks and bids else None
    }


def simulate_market_order(book, side: str, size: float):
    levels = book["asks"] if side == "buy" else book["bids"]
    best_price = levels[0][0]
    
    remaining = size
    total_cost = 0
    
    for price, available in levels:
        if remaining <= 0:
            break
        fill = min(remaining, available)
        total_cost += fill * price
        remaining -= fill
    
    if remaining > 0:
        return {"error": f"Not enough liquidity. {remaining:.5f} unfilled"}
    
    avg_price = total_cost / size
    slippage = ((avg_price - best_price) / best_price) * 100
    if side == "sell":
        slippage = -slippage
    
    return {
        "side": side,
        "size": size,
        "avg_price": avg_price,
        "best_price": best_price,
        "total_cost": total_cost,
        "slippage_pct": slippage
    }


if __name__ == "__main__":
    book = asyncio.run(get_orderbook("ETHUSDT", 50))
    print(f"Best Bid: {book['best_bid']}")
    print(f"Best Ask: {book['best_ask']}")
    print(f"Spread: {book['spread']}")