from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import Base, engine
from app.routers import auth, devices, readings


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="Device Telemetry API", version="1.0.0", lifespan=lifespan,
              description="REST API where devices (real or simulated) send temperature/humidity readings.")

app.include_router(auth.router)
app.include_router(devices.router)
app.include_router(readings.router)


@app.get("/health", tags=["health"])
def health():
    return {"status": "ok"}
