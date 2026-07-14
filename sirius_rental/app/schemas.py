from pydantic import BaseModel, Field, validator
from datetime import datetime
from typing import Optional, List


# === Room Schemas ===
class RoomCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    capacity: int = Field(..., ge=1)
    equipment: List[str] = []

    @validator('name')
    def not_empty(cls, v):
        if not v.strip():
            raise ValueError('Название не может быть пустым')
        return v.strip()


class RoomUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    capacity: Optional[int] = Field(None, ge=1)
    equipment: Optional[List[str]] = None


class RoomResponse(BaseModel):
    id: int
    name: str
    capacity: int
    equipment: List[str]
    created_at: datetime

    class Config:
        from_attributes = True  # ← ИСПРАВЛЕНО!


# === Booking Schemas ===
class BookingCreate(BaseModel):
    room_id: int
    user_name: str = Field(..., min_length=1, max_length=100)
    start_time: datetime
    end_time: datetime

    @validator('user_name')
    def not_empty(cls, v):
        if not v.strip():
            raise ValueError('Имя пользователя не может быть пустым')
        return v.strip()

    @validator('end_time')
    def validate_end_time(cls, v, values):
        if 'start_time' in values and v <= values['start_time']:
            raise ValueError('Время окончания должно быть позже времени начала')
        return v


class BookingResponse(BaseModel):
    id: int
    room_id: int
    user_name: str
    start_time: datetime
    end_time: datetime
    status: str
    created_at: datetime

    class Config:
        from_attributes = True  # ← ИСПРАВЛЕНО!