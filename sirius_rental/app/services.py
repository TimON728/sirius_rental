from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional, List
from fastapi import HTTPException, status

from app.models import Room, Booking, BookingStatus
from app.schemas import RoomCreate, RoomUpdate, BookingCreate


# === Room Services ===
def create_room(db: Session, data: RoomCreate) -> Room:
    room = Room(**data.dict())  # ← ИСПРАВЛЕНО!
    db.add(room)
    db.commit()
    db.refresh(room)
    return room


def get_room_by_id(db: Session, room_id: int) -> Room:
    room = db.query(Room).filter(Room.id == room_id).first()
    if not room:
        raise HTTPException(status_code=404, detail=f"Комната с ID {room_id} не найдена")
    return room


def get_rooms(db: Session, capacity: Optional[int] = None, equipment: Optional[str] = None):
    query = db.query(Room)
    if capacity:
        query = query.filter(Room.capacity >= capacity)
    if equipment:
        query = query.filter(Room.equipment.contains([equipment]))
    return query.all()


def update_room(db: Session, room_id: int, data: RoomUpdate) -> Room:
    room = get_room_by_id(db, room_id)
    update_data = data.dict(exclude_unset=True)  # ← ИСПРАВЛЕНО!
    for key, value in update_data.items():
        setattr(room, key, value)
    db.commit()
    db.refresh(room)
    return room


def delete_room(db: Session, room_id: int) -> None:
    room = get_room_by_id(db, room_id)
    db.delete(room)
    db.commit()


# === Booking Services ===
def check_availability(db: Session, room_id: int, start: datetime, end: datetime) -> bool:
    booking = db.query(Booking).filter(
        Booking.room_id == room_id,
        Booking.status == BookingStatus.ACTIVE,
        Booking.start_time < end,
        Booking.end_time > start
    ).first()
    return booking is None


def create_booking(db: Session, data: BookingCreate) -> Booking:
    get_room_by_id(db, data.room_id)

    if not check_availability(db, data.room_id, data.start_time, data.end_time):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Пространство уже забронировано на это время"
        )

    booking = Booking(**data.dict())  # ← ИСПРАВЛЕНО!
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return booking


def cancel_booking(db: Session, booking_id: int) -> Booking:
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Бронирование с ID {booking_id} не найдено"
        )
    booking.status = BookingStatus.CANCELLED
    db.commit()
    db.refresh(booking)
    return booking


def get_bookings_by_room_and_date(db: Session, room_id: int, date: str) -> List[Booking]:
    get_room_by_id(db, room_id)

    try:
        target_date = datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Неверный формат даты. Используйте YYYY-MM-DD"
        )

    start_day = target_date.replace(hour=0, minute=0, second=0)
    end_day = target_date.replace(hour=23, minute=59, second=59)

    return db.query(Booking).filter(
        Booking.room_id == room_id,
        Booking.start_time >= start_day,
        Booking.start_time <= end_day
    ).order_by(Booking.start_time).all()


def get_available_rooms(
        db: Session,
        start: datetime,
        end: datetime,
        capacity: Optional[int] = None
) -> List[Room]:
    query = db.query(Room)
    if capacity:
        query = query.filter(Room.capacity >= capacity)

    rooms = query.all()
    return [
        room for room in rooms
        if check_availability(db, room.id, start, end)
    ]