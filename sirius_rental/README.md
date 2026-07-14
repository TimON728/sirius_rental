**Описание проекта**

REST API сервис для управления переговорными комнатами и учебными пространствами. Позволяет бронировать пространства на конкретное время с проверкой доступности.

Стек технологий:

- Python 3.11
- FastAPI
- SQLAlchemy
- SQLite
- Docker

**Быстрый старт**

**Требования:**

- Python 3.11 или выше
- Pip

**Установка и запуск**:

1.  Создать виртуальное окружение:

\-3.11 -m venv venv

2.  Активировать:

(Windows)venv\\Scripts\\activate

3.  Установить зависимости

pip install -r requirements.txt

4.  Запустить сервер

uvicorn app.main:app --reload

**Проверка работы**

Откройте в браузере:

http://localhost:8000

Должен появиться ответ:

{"message": "Сириус.Аренда API", "docs": "/api/docs", "health": "/health"}

**Документация API**

**Интерактивная документация (Swagger UI)**:

http://localhost:8000/api/docs

**Все эндпоинты**

| Метод | URL | Описание | Тело запроса | Ответ |
| --- | --- | --- | --- | --- |
| POST | /rooms | Создать пространство | {"name": "str", "capacity": int, "equipment": \["str"\]} | 201, объект |
| GET | /rooms | Список пространств | ?capacity=10&equipment=проектор (опц.) | 200, список |
| GET | /rooms/available | Свободные пространства | ?start=...&end=...&capacity=... | 200, список |
| GET | /rooms/{id} | Детали пространства | \-  | 200, объект |
| PUT | /rooms/{id} | Обновить пространство | {"name": "str", "capacity": int} (опц.) | 200, объект |
| DELETE | /rooms/{id} | Удалить пространство | \-  | 200, сообщение |
| POST | /bookings | Создать бронирование | {"room_id": int, "user_name": "str", "start_time": "datetime", "end_time": "datetime"} | 201, объект |
| DELETE | /bookings/{id} | Отменить бронирование | \-  | 200, объект |
| GET | /rooms/{id}/bookings | Расписание на дату | ?date=YYYY-MM-DD | 200, список |

**Модели данных**

Room (Пространство)

| Поле | Тип | Описание |
| --- | --- | --- |
| id  | Integer | Уникальный идентификатор |
| name | String | Название пространства |
| capacity | Integer | Вместимость в человеках |
| equipment | JSON | Список оборудования |
| created_at | DateTime | Дата создания |

**Booking (Бронирование)**

| Поле | Тип | Описание |
| --- | --- | --- |
| id  | Integer | Уникальный идентификатор |
| room_id | Integer | ID пространства (внешний ключ) |
| user_name | String | Имя пользователя |
| start_time | DateTime | Время начала |
| end_time | DateTime | Время окончания |
| status | Enum | Статус (активно/отменено) |
| created_at | DateTime | Дата создания |

**Статусы HTTP**

| Статус | Описание |
| --- | --- |
| 200 OK | Успешный запрос |
| 201 Created | Объект создан |
| 400 Bad Request | Ошибка валидации |
| 404 Not Found | Объект не найден |
| 409 Conflict | Конфликт (пространство занято) |
| 500 Internal Server Error | Внутренняя ошибка сервера |

**Тестирование**

Введите:

pytest tests/ -v

Результат:

test_api.py::test_create_room PASSED

test_api.py::test_get_rooms_list PASSED

test_api.py::test_booking_conflict PASSED

test_api.py::test_get_room_bookings PASSED

test_api.py::test_room_not_found PASSED

**Docker**

docker-compose up --build

Приложение будет доступно по адресу: http://localhost:8000

**Структура проекта**

sirius-rental/

├── app/│

├── main.py # Точка входа

│ ├── database.py # Подключение к БД

│ ├── models.py # Модели SQLAlchemy

│ ├── schemas.py # Схемы Pydantic

│ ├── services.py # Бизнес-логика

│ └── routes.py # Эндпоинты API

├── tests/

│ └── test_api.py # Тесты

├── docker-compose.yml

├── Dockerfile

├── requirements.txt

└── README.md

Автор: Андронов Тимофей Алексеевич  
Трек: Разработка и управление программным обеспечением  
Конкурс: Всероссийский ИТ-раунд