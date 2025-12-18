import asyncio
from binance_connector import binance_connector


async def get_funding_rates():
    client = await binance_connector()
    rates = await client.futures_funding_rate()
    await client.close_connection()
    
    # Clean format {symbol: rate}
    # Strip USDT/USDC suffix for matching with Lighter
    funding = {}
    for r in rates:
        symbol = r['symbol']
        rate = float(r['fundingRate'])
        
        # Normalize symbol (remove USDT/USDC)
        clean_symbol = symbol.replace('USDT', '').replace('USDC', '')
        
        # Skip duplicates, keep USDT version
        if clean_symbol in funding:
            continue
            
        funding[clean_symbol] = {
            "symbol": symbol,  # Original Binance symbol
            "rate": rate
        }
    
    return funding


if __name__ == "__main__":
    rates = asyncio.run(get_funding_rates())
    
    # Sort by absolute rate (biggest opportunities first)
    sorted_rates = sorted(rates.items(), key=lambda x: abs(x[1]['rate']), reverse=True)
    
    print("=" * 55)
    print("BINANCE FUNDING RATES")
    print("=" * 55)
    print(f"{'Symbol':<12} {'Rate':<14} {'8h APR':<12}")
    print("-" * 55)
    
    for symbol, data in sorted_rates[:30]:
        apr = data['rate'] * 3 * 365 * 100  # 8h funding, 3x per day
        print(f"{symbol:<12} {data['rate']:<14.8f} {apr:>8.2f}%")
    
    print("-" * 55)
    print(f"Total markets: {len(rates)}")