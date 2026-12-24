from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class UserCreate(BaseModel):
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    password: str = Field(min_length=8, max_length=72)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class DeviceCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    location: str | None = Field(default=None, max_length=100)


class DeviceOut(DeviceCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int


class ReadingCreate(BaseModel):
    temperature: float = Field(ge=-60, le=150, description="Celsius")
    humidity: float = Field(ge=0, le=100, description="Percent")


class ReadingOut(ReadingCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime


class ReadingSummary(BaseModel):
    count: int
    avg_temperature: float | None
    min_temperature: float | None
    max_temperature: float | None
    avg_humidity: float | None
