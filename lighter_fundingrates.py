import lighter
import asyncio

URL = "https://mainnet.zklighter.elliot.ai"


async def get_funding_rates():
    client = lighter.ApiClient(lighter.Configuration(host=URL))
    api = lighter.FundingApi(client)
    response = await api.funding_rates()
    await client.close()
    return response
