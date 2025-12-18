# use:
# from lighter_orderbook import get_orderbook

# book = await get_orderbook(1)
# book["best_bid"]   # (89426.6, 0.02797)
# book["best_ask"]   # (89428.0, 0.02236)
# book["spread"]     # 1.4
# book["bids"][:5]   # Top 5 bid levels
# book["asks"][:5]   # Top 5 ask levels

import lighter
import asyncio

URL = "https://mainnet.zklighter.elliot.ai"


async def get_orderbook(market_id: int, limit: int = 50):
    client = lighter.ApiClient(lighter.Configuration(host=URL))
    api = lighter.OrderApi(client)
    response = await api.order_book_orders(market_id=market_id, limit=limit)
    await client.close()
    
    # Aggregate by price level
    asks = {}
    for order in response.asks:
        price = float(order.price)
        size = float(order.remaining_base_amount)
        asks[price] = asks.get(price, 0) + size
    
    bids = {}
    for order in response.bids:
        price = float(order.price)
        size = float(order.remaining_base_amount)
        bids[price] = bids.get(price, 0) + size
    
    # Sort: asks ascending, bids descending
    sorted_asks = sorted(asks.items(), key=lambda x: x[0])
    sorted_bids = sorted(bids.items(), key=lambda x: x[0], reverse=True)
    
    return {
        "asks": sorted_asks,  # [(price, size), ...] lowest first
        "bids": sorted_bids,  # [(price, size), ...] highest first
        "best_ask": sorted_asks[0] if sorted_asks else None,
        "best_bid": sorted_bids[0] if sorted_bids else None,
        "spread": sorted_asks[0][0] - sorted_bids[0][0] if sorted_asks and sorted_bids else None
    }


if __name__ == "__main__":
    book = asyncio.run(get_orderbook(1))
    