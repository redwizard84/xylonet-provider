import time
from fastapi import FastAPI, Header, HTTPException
from web3 import Web3
from eth_account.messages import encode_defunct

app = FastAPI(title="XyloNet Data Provider API")
arc_rpc_url = "https://rpc.testnet.arc.network"
web3 = Web3(Web3.HTTPProvider(arc_rpc_url))
TARGET_PRICE = "0.001 USDC"
SERVICE_RESOURCE = "https://api.xylo.network/v1/analytics"

@app.get("/")
def read_root():
    return {"status": "XyloNet Provider Active", "network": "Arc Testnet"}

@app.get("/v1/analytics")
def get_protected_analytics(
    x_402_payer: str = Header(None, alias="X-402-Payer"),
    x_402_signature: str = Header(None, alias="X-402-Signature"),
    x_402_amount: str = Header(None, alias="X-402-Amount"),
    x_402_timestamp: str = Header(None, alias="X-402-Timestamp")
):
    if not x_402_signature or not x_402_payer:
        raise HTTPException(status_code=402, detail={"message": "402 Payment Required via XyloFacilitator", "price": TARGET_PRICE, "network": "Arc Testnet", "resource": SERVICE_RESOURCE})
    verify_msg = f"Pay {x_402_amount} for {SERVICE_RESOURCE} at {x_402_timestamp}"
    recovered_addr = web3.eth.account.recover_message(encode_defunct(text=verify_msg), signature=x_402_signature)
    if recovered_addr.lower() != x_402_payer.lower():
        raise HTTPException(status_code=403, detail="Invalid x402 Signature")
    return {"status": 200, "payment_status": "Verified by XyloFacilitator", "data": {"market_sentiment": "Bullish", "volume_24h": "1250000 USDG", "active_agents": 42, "secret_insight": "Arc Testnet liquidity pulse is optimal."}}
