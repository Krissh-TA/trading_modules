import asyncio
import lighter
#, ACCOUNT_INDEX, URL


async def get_balance():
    client = lighter.ApiClient(lighter.Configuration(host="https://mainnet.zklighter.elliot.ai"))
    account_api = lighter.AccountApi(client)
    
    response = await account_api.account(
        by="index",
        value=str(530619)
    )
    
    account = response.accounts[0]
    print(f"Balance: {account.collateral} USDC")
    
    await client.close()
    asyncio.run(get_balance())
    
asyncio.run(get_balance())