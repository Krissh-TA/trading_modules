"""
Shared Signer Module - Single signer instance for all trading

Usage:
    from shared_signer import get_shared_signer, init_signer
    
    # At startup
    await init_signer()
    
    # In trading modules
    signer = get_shared_signer()
"""

import lighter
from typing import Optional

# Config
URL = "https://mainnet.zklighter.elliot.ai"
API_KEY_PRIVATE_KEY = "4157e7771f5659be7137f406dc7f30c87a044333c94a26347135842164df6b556dfbf8c36021e01e"   
ACCOUNT_INDEX = 530619    
API_KEY_INDEX = 4         

# Singleton signer - shared across all modules
_shared_signer: Optional[lighter.SignerClient] = None


async def init_signer() -> bool:
    """Initialize the shared signer at startup. Call once."""
    global _shared_signer
    
    if _shared_signer is not None:
        return True
        
    try:
        _shared_signer = lighter.SignerClient(
            URL,                                    
            ACCOUNT_INDEX,                          
            {API_KEY_INDEX: API_KEY_PRIVATE_KEY}
        )
        err = _shared_signer.check_client()
        if err:
            print(f"Signer check failed: {err}")
            _shared_signer = None
            return False
            
        print("Signed in!")
        return True
        
    except Exception as e:
        print(f"❌ Failed to init signer: {e}")
        _shared_signer = None
        return False


def get_shared_signer() -> lighter.SignerClient:
    """Get the shared signer. Must call init_signer() first."""
    global _shared_signer
    if _shared_signer is None:
        raise Exception("Signer not initialized. Call init_signer() first.")
    return _shared_signer


def is_initialized() -> bool:
    """Check if signer is initialized"""
    return _shared_signer is not None


if __name__ == "__main__":
    import asyncio
    
    async def test():
        print("Initializing signer...")
        success = await init_signer()
        print(f"Success: {success}")
        
        if success:
            signer = get_shared_signer()
            print(f"Signer: {signer}")
            
    asyncio.run(test())