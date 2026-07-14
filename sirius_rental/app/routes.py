from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime

from app.database import get_db
from app.schemas import (
    RoomCreate, RoomUpdate, RoomResponse,
    BookingCreate, BookingResponse
)
from app import services

router = APIRouter()


# === Room Endpoints ===
@router.post("/rooms", response_model=RoomResponse, status_code=status.HTTP_201_CREATED)
def create_room(data: RoomCreate, db: Session = Depends(get_db)):
    return services.create_room(db, data)


@router.get("/rooms", response_model=List[RoomResponse])
def get_rooms(
        capacity: Optional[int] = Query(None, ge=1),
        equipment: Optional[str] = Query(None),
        db: Session = Depends(get_db)
):
    return services.get_rooms(db, capacity, equipment)


@router.get("/rooms/available", response_model=List[RoomResponse])
def get_available_rooms(
        start: str = Query(..., description="ISO формат: 2026-07-14T10:00:00"),
        end: str = Query(..., description="ISO формат: 2026-07-14T11:00:00"),
        capacity: Optional[int] = Query(None, ge=1),
        db: Session = Depends(get_db)
):
    try:
        start_dt = datetime.fromisoformat(start.replace('Z', '+00:00'))
        end_dt = datetime.fromisoformat(end.replace('Z', '+00:00'))
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Неверный формат даты. Используйте ISO формат (YYYY-MM-DDTHH:MM:SS)"
        )

    if end_dt <= start_dt:
        raise HTTPException(
            status_code=400,
            detail="Время окончания должно быть позже времени начала"
        )

    return services.get_available_rooms(db, start_dt, end_dt, capacity)


@router.get("/rooms/{room_id}", response_model=RoomResponse)
def get_room(room_id: int, db: Session = Depends(get_db)):
    return services.get_room_by_id(db, room_id)


@router.put("/rooms/{room_id}", response_model=RoomResponse)
def update_room(room_id: int, data: RoomUpdate, db: Session = Depends(get_db)):
    return services.update_room(db, room_id, data)


@router.delete("/rooms/{room_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_room(room_id: int, db: Session = Depends(get_db)):
    services.delete_room(db, room_id)


# === Booking Endpoints ===
@router.post("/bookings", response_model=BookingResponse, status_code=status.HTTP_201_CREATED)
def create_booking(data: BookingCreate, db: Session = Depends(get_db)):
    return services.create_booking(db, data)


@router.delete("/bookings/{booking_id}", response_model=BookingResponse)
def cancel_booking(booking_id: int, db: Session = Depends(get_db)):
    return services.cancel_booking(db, booking_id)


@router.get("/rooms/{room_id}/bookings", response_model=List[BookingResponse])
def get_room_bookings(
        room_id: int,
        date: str = Query(..., description="Дата в формате YYYY-MM-DD"),
        db: Session = Depends(get_db)
):
    return services.get_bookings_by_room_and_date(db, room_id, date)