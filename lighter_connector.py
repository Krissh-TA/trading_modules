#this is a signin into lighter module
# to use import lighter_connector
# then asyncio.run(lighter_connector())

import lighter
import asyncio


API_KEY_PRIVATE_KEY = "4157e7771f5659be7137f406dc7f30c87a044333c94a26347135842164df6b556dfbf8c36021e01e"   
ACCOUNT_INDEX = 530619    
API_KEY_INDEX = 4         
URL = "https://mainnet.zklighter.elliot.ai"

async def lighter_connector():
    # Create signer - POSITIONAL ARGS
    signer = lighter.SignerClient(
        URL,                                    
        ACCOUNT_INDEX,                          
        {API_KEY_INDEX: API_KEY_PRIVATE_KEY}    )
    
    # Check connection
    err = signer.check_client()
    if err:
        print(f"Error: {err}")
        return None
        
    print("Signed in!")
    return signer


