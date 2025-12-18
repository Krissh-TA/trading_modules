import asyncio
from lighter_fundingrates import get_funding_rates as get_lighter_raw
from binance_fundingrates import get_funding_rates as get_binance_funding


async def get_lighter_funding():
    response = await get_lighter_raw()
    
    lighter_rates = {}
    for rate in response.funding_rates:
        if rate.exchange == "lighter":
            lighter_rates[rate.symbol] = {
                "market_id": rate.market_id,
                "rate": rate.rate  # Hourly rate
            }
    return lighter_rates


async def funding_scanner():
    # Fetch both in parallel
    lighter_rates, binance_rates = await asyncio.gather(
        get_lighter_funding(),
        get_binance_funding()
    )
    
    opportunities = []
    
    # Find matching symbols
    for symbol, lighter_data in lighter_rates.items():
        # Skip forex/stocks
        if symbol in ['EURUSD', 'USDJPY', 'XAU', 'XAG', 'AAPL', 'GOOGL', 'TSLA', 'NVDA', 'AMZN', 'META', 'MSFT']:
            continue
        
        # Normalize symbol for Binance matching
        binance_symbol = symbol.replace('1000', '')  # 1000PEPE -> PEPE
        
        if binance_symbol not in binance_rates:
            continue
        
        binance_data = binance_rates[binance_symbol]
        
        # Normalize rates to HOURLY for comparison
        lighter_hourly = lighter_data["rate"]  # Already hourly
        binance_hourly = binance_data["rate"] / 8  # 8h -> hourly
        
        # Calculate spread (what you earn if you arb)
        spread = abs(lighter_hourly - binance_hourly)
        
        # Determine direction
        if lighter_hourly > binance_hourly:
            # Lighter pays more -> Short Lighter, Long Binance
            direction = "SHORT_LIGHTER"
            earn_rate = lighter_hourly  # You receive this
            pay_rate = binance_hourly   # You pay this
        else:
            # Binance pays more -> Short Binance, Long Lighter
            direction = "SHORT_BINANCE"
            earn_rate = binance_hourly  # You receive this
            pay_rate = lighter_hourly   # You pay this
        
        # Net hourly rate you earn
        net_hourly = earn_rate - pay_rate
        net_daily = net_hourly * 24
        net_apr = net_hourly * 24 * 365 * 100
        
        opportunities.append({
            "symbol": symbol,
            "market_id": lighter_data["market_id"],
            "binance_symbol": binance_data["symbol"],
            "lighter_rate": lighter_hourly,
            "binance_rate": binance_hourly,
            "direction": direction,
            "net_hourly": net_hourly,
            "net_daily": net_daily,
            "net_apr": net_apr
        })
    
    # Sort by APR (best first)
    opportunities.sort(key=lambda x: x["net_apr"], reverse=True)
    
    return opportunities


def display_opportunities(opps, min_apr=10):
    print("=" * 90)
    print("FUNDING ARBITRAGE OPPORTUNITIES (Lighter vs Binance)")
    print("=" * 90)
    print(f"{'Symbol':<10} {'Direction':<16} {'Lighter/h':<12} {'Binance/h':<12} {'Net APR':<10}")
    print("-" * 90)
    
    count = 0
    for opp in opps:
        if opp["net_apr"] < min_apr:
            continue
        
        direction = "⬇️ L / ⬆️ B" if opp["direction"] == "SHORT_LIGHTER" else "⬆️ L / ⬇️ B"
        
        print(f"{opp['symbol']:<10} {direction:<16} {opp['lighter_rate']*100:>10.4f}% {opp['binance_rate']*100:>10.4f}% {opp['net_apr']:>8.1f}%")
        count += 1
    
    print("-" * 90)
    print(f"Found {count} opportunities above {min_apr}% APR")
    print("\n⬇️ = SHORT (earn funding)  |  ⬆️ = LONG (pay funding)")
    print("L = Lighter  |  B = Binance")


if __name__ == "__main__":
    opps = asyncio.run(funding_scanner())
    display_opportunities(opps, min_apr=5)
    
    # Top 5 as usable data
    print("\n\nTOP 5 AS DATA:")
    for opp in opps[:5]:
        print(opp)
