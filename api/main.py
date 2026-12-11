"""Radio registration, usage and payout API that sits next to an Open5GS core.

Early prototype: no authentication, and radio status is a placeholder.
"""
import os
from datetime import datetime

from fastapi import APIRouter, FastAPI, HTTPException
from motor.motor_asyncio import AsyncIOMotorClient
from pydantic import BaseModel

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DB_NAME = "open5gs_api"
PAYOUT_USD_PER_GB = 0.10

app = FastAPI()
db = AsyncIOMotorClient(MONGO_URI)[DB_NAME]


class RadioRegistration(BaseModel):
    serial: str
    imsi: str
    enb_id: str
    user_id: str


radio_router = APIRouter()
usage_router = APIRouter()
payout_router = APIRouter()


@radio_router.post("/register-radio")
async def register_radio(data: RadioRegistration):
    if await db.radios.find_one({"imsi": data.imsi}):
        raise HTTPException(status_code=400, detail="Radio already registered")

    new_radio = data.dict()
    new_radio["registered"] = True
    new_radio["created_at"] = datetime.utcnow()
    await db.radios.insert_one(new_radio)

    await db.users.update_one(
        {"_id": data.user_id},
        {"$addToSet": {"radios": data.serial}},
        upsert=True,
    )
    return {"msg": "Radio registered successfully"}


@radio_router.get("/radio-status/{imsi}")
async def get_radio_status(imsi: str):
    if not await db.radios.find_one({"imsi": imsi}):
        raise HTTPException(status_code=404, detail="Radio not found")
    # Placeholder: a real deployment would ask Open5GS or Prometheus.
    return {"imsi": imsi, "online": True}


async def total_usage_mb(user_id: str) -> float:
    records = await db.usage.find({"user_id": user_id}).to_list(length=2000)
    return sum(r["data_used_MB"] for r in records)


@usage_router.get("/usage/{user_id}")
async def get_usage(user_id: str):
    return {"user_id": user_id, "total_usage_MB": await total_usage_mb(user_id)}


@payout_router.get("/payout/{user_id}")
async def get_payout(user_id: str):
    total_gb = await total_usage_mb(user_id) / 1024
    return {"user_id": user_id, "payout_usd": round(total_gb * PAYOUT_USD_PER_GB, 2)}


app.include_router(radio_router)
app.include_router(usage_router)
app.include_router(payout_router)


@app.get("/")
async def root():
    return {"msg": "Open5GS API is running"}
