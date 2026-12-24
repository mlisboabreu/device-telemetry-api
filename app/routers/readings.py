from datetime import datetime

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_owned_device
from app.models import Device, Reading
from app.schemas import ReadingCreate, ReadingOut, ReadingSummary

router = APIRouter(prefix="/devices/{device_id}/readings", tags=["readings"])


@router.post("", response_model=ReadingOut, status_code=status.HTTP_201_CREATED)
def add_reading(data: ReadingCreate, device: Device = Depends(get_owned_device),
                db: Session = Depends(get_db)):
    reading = Reading(**data.model_dump(), device_id=device.id)
    db.add(reading)
    db.commit()
    db.refresh(reading)
    return reading


@router.get("", response_model=list[ReadingOut])
def list_readings(since: datetime | None = None, limit: int = Query(50, ge=1, le=500),
                  device: Device = Depends(get_owned_device), db: Session = Depends(get_db)):
    query = select(Reading).where(Reading.device_id == device.id)
    if since:
        query = query.where(Reading.created_at >= since)
    return db.scalars(query.order_by(Reading.created_at.desc(), Reading.id.desc()).limit(limit)).all()


@router.get("/summary", response_model=ReadingSummary)
def summary(device: Device = Depends(get_owned_device), db: Session = Depends(get_db)):
    row = db.execute(
        select(
            func.count(Reading.id),
            func.avg(Reading.temperature),
            func.min(Reading.temperature),
            func.max(Reading.temperature),
            func.avg(Reading.humidity),
        ).where(Reading.device_id == device.id)
    ).one()
    count, avg_t, min_t, max_t, avg_h = row
    r = lambda v: None if v is None else round(float(v), 2)
    return ReadingSummary(count=count, avg_temperature=r(avg_t), min_temperature=r(min_t),
                          max_temperature=r(max_t), avg_humidity=r(avg_h))
