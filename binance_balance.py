import asyncio
from binance_connector import binance_connector


async def get_balance():
    client = await binance_connector()
    account = await client.futures_account()
    await client.close_connection()
    
    balances = {}
    for asset in account['assets']:
        bal = float(asset['walletBalance'])
        if bal > 0:
            balances[asset['asset']] = {
                "wallet": bal,
                "available": float(asset['availableBalance']),
                "pnl": float(asset['unrealizedProfit'])
            }
    
    return balances


if __name__ == "__main__":
    bal = asyncio.run(get_balance())
    print(bal)