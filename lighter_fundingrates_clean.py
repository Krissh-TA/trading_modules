import asyncio
from lighter_fundingrates import get_funding_rates


async def get_lighter_funding():
    response = await get_funding_rates()
    
    lighter_rates = {}
    for rate in response.funding_rates:
        if rate.exchange == "lighter":
            lighter_rates[rate.symbol] = {
                "market_id": rate.market_id,
                "rate": rate.rate
            }
    
    return lighter_rates


if __name__ == "__main__":
    rates = asyncio.run(get_lighter_funding())
