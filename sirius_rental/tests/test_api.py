import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime, timedelta

import sys
import os

# Добавляем путь к корневой папке проекта
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.main import app
from app.database import Base, get_db

# Тестовая БД (в памяти, чтобы не трогать основную)
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_database():
    """Автоматически создаёт и удаляет таблицы для каждого теста"""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


# ============================================
# ТЕСТ 1: Создание комнаты
# ============================================
def test_create_room():
    response = client.post("/rooms", json={
        "name": "Тестовая комната",
        "capacity": 10,
        "equipment": ["проектор", "доска"]
    })
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Тестовая комната"
    assert data["capacity"] == 10
    assert "проектор" in data["equipment"]


# ============================================
# ТЕСТ 2: Получение списка комнат
# ============================================
def test_get_rooms_list():
    # Создаём две комнаты
    client.post("/rooms", json={"name": "Room 1", "capacity": 5, "equipment": []})
    client.post("/rooms", json={"name": "Room 2", "capacity": 15, "equipment": ["проектор"]})

    response = client.get("/rooms")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2


# ============================================
# ТЕСТ 3: Конфликт бронирований
# ============================================
def test_booking_conflict():
    # Создаём комнату
    room = client.post("/rooms", json={
        "name": "Конференц-зал",
        "capacity": 20,
        "equipment": []
    }).json()

    start = datetime.now() + timedelta(days=1)
    end = start + timedelta(hours=1)

    # Первое бронирование (успешное)
    response1 = client.post("/bookings", json={
        "room_id": room["id"],
        "user_name": "Иван Петров",
        "start_time": start.isoformat(),
        "end_time": end.isoformat()
    })
    assert response1.status_code == 201

    # Второе бронирование (конфликт — пересечение по времени)
    response2 = client.post("/bookings", json={
        "room_id": room["id"],
        "user_name": "Петр Иванов",
        "start_time": (start + timedelta(minutes=30)).isoformat(),
        "end_time": (end + timedelta(minutes=30)).isoformat()
    })
    assert response2.status_code == 409
    assert "забронировано" in response2.json()["detail"]


# ============================================
# ТЕСТ 4: Получение расписания на дату
# ============================================
def test_get_room_bookings():
    # Создаём комнату
    room = client.post("/rooms", json={
        "name": "Комната для теста",
        "capacity": 5,
        "equipment": []
    }).json()

    # Создаём бронирование
    start = datetime.now() + timedelta(days=1)
    end = start + timedelta(hours=1)
    client.post("/bookings", json={
        "room_id": room["id"],
        "user_name": "Тестовый пользователь",
        "start_time": start.isoformat(),
        "end_time": end.isoformat()
    })

    # Получаем расписание
    date_str = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
    response = client.get(f"/rooms/{room['id']}/bookings?date={date_str}")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1


# ============================================
# ТЕСТ 5: Ошибка 404 (комната не найдена)
# ============================================
def test_room_not_found():
    response = client.get("/rooms/999")
    assert response.status_code == 404