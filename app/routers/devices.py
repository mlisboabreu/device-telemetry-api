from fastapi import APIRouter, Depends, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user, get_owned_device
from app.models import Device, User
from app.schemas import DeviceCreate, DeviceOut

router = APIRouter(prefix="/devices", tags=["devices"])


@router.post("", response_model=DeviceOut, status_code=status.HTTP_201_CREATED)
def create_device(data: DeviceCreate, user: User = Depends(get_current_user),
                  db: Session = Depends(get_db)):
    device = Device(**data.model_dump(), owner_id=user.id)
    db.add(device)
    db.commit()
    db.refresh(device)
    return device


@router.get("", response_model=list[DeviceOut])
def list_devices(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.scalars(select(Device).where(Device.owner_id == user.id).order_by(Device.id)).all()


@router.get("/{device_id}", response_model=DeviceOut)
def get_device(device: Device = Depends(get_owned_device)):
    return device


@router.delete("/{device_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_device(device: Device = Depends(get_owned_device), db: Session = Depends(get_db)):
    db.delete(device)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
