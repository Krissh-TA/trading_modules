from binance.client import Client
from binance import AsyncClient

API_KEY = "P1IKpGu9NRXLvWWvjXAOu58Pfb2LKrlyMRDWcxyridLhuzPPzQGUpq1wyZPtddZM"
API_SECRET = "RxMrtKqZTmdFtk17j6Vh4adcCL81EuGspKEoefWmR6HTn5ANDGZzv5LWdVhf6aUu"


async def binance_connector():
    client = await AsyncClient.create(API_KEY, API_SECRET)
    return client


# Sync version if needed
def binance_connector_sync():
    return Client(API_KEY, API_SECRET)