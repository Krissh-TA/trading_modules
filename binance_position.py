import asyncio
from binance_connector import binance_connector


async def get_positions():
    client = await binance_connector()
    positions = await client.futures_position_information()
    await client.close_connection()
    
    # Filter non-zero positions
    open_positions = {}
    for pos in positions:
        size = float(pos['positionAmt'])
        if size != 0:
            open_positions[pos['symbol']] = {
                "size": size,
                "side": "LONG" if size > 0 else "SHORT",
                "entry_price": float(pos['entryPrice']),
                "mark_price": float(pos['markPrice']),
                "pnl": float(pos['unRealizedProfit']),
                "leverage": int(pos['leverage'])
            }
    
    return open_positions


if __name__ == "__main__":
    pos = asyncio.run(get_positions())
    print(pos)