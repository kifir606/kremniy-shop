# Кремний – ПР 3 и ПР 4: сервер, база данных, развёртывание

Вариант 2 «Магазин компьютерной техники» – сравнение двух-трёх моделей по характеристикам в одной таблице.

**Адрес приложения:** https://ВАШ-АДРЕС.onrender.com ← впишите после размещения
**Тестовая учётная запись:** `demo@example.com`, пароль задаётся переменной `DEMO_USER_PASSWORD` (сообщается преподавателю на защите)

## Что сделано

- Сервер на FastAPI, база SQLite из 11 связанных таблиц, в каталоге 24 товара с 244 значениями характеристик.
- Все страницы получают данные с сервера через `fetch`: каталог фильтруется на сервере, таблицу сравнения с лучшими значениями строит сервер.
- Регистрация и вход, пароль хранится только как хеш bcrypt.
- После входа доступен личный кабинет: свои заказы со статусом и сохранённые сравнения. Оформить заказ и сохранить сравнение может только вошедший пользователь – это проверяет сервер.
- При заказе сервер сам берёт цены из базы, проверяет остатки, уменьшает их, заново считает стоимость доставки по координатам.
- Все SQL-запросы параметризованные.
- ПР 4: зависимости зафиксированы, настройки вынесены в переменные окружения, есть `Dockerfile`, `docker-compose.yml` и `render.yaml`.

## Запуск без Docker

Нужен Python 3.11 или новее (https://www.python.org/downloads/). Компилировать ничего не нужно.

```bash
cd pr3-pr4-server
python3 -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                  # затем впишите в .env DEMO_USER_PASSWORD
uvicorn app.main:app --reload
```

Откройте http://127.0.0.1:8000. Документация API: http://127.0.0.1:8000/docs.
База `data/shop.db` создаётся и заполняется сама при первом запуске. Чтобы начать с чистой базы, остановите сервер и удалите папку `data`.

## Запуск через Docker

```bash
cd pr3-pr4-server
cp .env.example .env
docker compose up --build
```

Откройте http://localhost:8000. База хранится в томе `app-data`; `docker compose down -v` удаляет её вместе с томом.

## Переменные окружения

| Переменная | Зачем |
|---|---|
| `SECRET_KEY` | ключ подписи cookie сессии |
| `DATABASE_PATH` | путь к файлу SQLite |
| `COOKIE_SECURE` | `true` на хостинге: cookie передаётся только по HTTPS |
| `SESSION_DAYS` | сколько дней действует вход |
| `DEMO_USER_EMAIL`, `DEMO_USER_PASSWORD` | тестовая учётная запись, создаётся при запуске |
| `PORT` | порт сервера (хостинг задаёт сам) |

Локально переменные читаются из файла `.env` (библиотека python-dotenv). Файл `.env` и база в репозиторий не попадают (`.gitignore`), в образ – тоже (`.dockerignore`).

## Структура базы данных

```
categories ──< spec_definitions
    │                 │
    └──< products ──< product_specs  (значение характеристики товара)
            │  └────< product_images (3 ракурса)
            │
users ──< comparisons ──< comparison_items >── products
  │
  ├──< orders ──< order_items >── products
  └──< feedback (user_id может быть пустым)
```

**categories** – категории (3 записи): id (PK), slug (UNIQUE: laptops, monitors, desktops), name, name_one, position.

**spec_definitions** – какие характеристики есть у категории (31 запись)
| поле | тип | описание |
|---|---|---|
| id | INTEGER, PK | |
| category_id | INTEGER, FK → categories.id | категория |
| key | TEXT | код: ram, weight, refresh… (UNIQUE вместе с category_id) |
| label, unit | TEXT | название и единица: «Вес», «кг» |
| better | TEXT, CHECK max/min или NULL | что считается лучшим при сравнении |
| position | INTEGER | порядок строк в таблице |

**products** – товары (основная таблица, 24 записи)
| поле | тип | описание |
|---|---|---|
| id | INTEGER, PK | |
| category_id | INTEGER, FK → categories.id | |
| slug | TEXT, UNIQUE | имя для файлов изображений |
| name, brand | TEXT | модель и производитель |
| price | INTEGER, CHECK > 0 | цена в рублях |
| stock | INTEGER, CHECK ≥ 0 | остаток на складе |
| image | TEXT | главное изображение для карточки |
| short_description, description | TEXT | |
| is_featured | INTEGER 0/1 | показывать на главной |

**product_images** – id, product_id (FK, ON DELETE CASCADE), position, path, view («вид спереди»…).

**product_specs** – значения характеристик, связь «многие ко многим» между товарами и характеристиками:
product_id (FK → products.id), spec_id (FK → spec_definitions.id), value_num (REAL – для чисел, по ним ищется лучшее), value_text (TEXT – для строк); первичный ключ (product_id, spec_id). Если строки нет – характеристика у товара отсутствует (например, видеопамять у компьютера со встроенной графикой), в таблице выводится «—».

**users** – id, name, email (UNIQUE), password_hash (bcrypt), created_at.

**comparisons** – сохранённые сравнения: id, user_id (FK → users.id, ON DELETE CASCADE), category_id (FK), name, created_at.
**comparison_items** – comparison_id (FK, CASCADE), product_id (FK), position; PK (comparison_id, product_id).

**orders** – заказы: id, user_id (FK, CASCADE), status (по умолчанию «Принят»), customer_name, phone, delivery_method (CHECK pickup/courier), address, distance_km, delivery_cost, items_total, total, comment, created_at.
**order_items** – order_id (FK, CASCADE), product_id (FK), quantity (CHECK 1–5), price (цена на момент заказа); PK (order_id, product_id).

**feedback** – сообщения из формы: id, user_id (FK, ON DELETE SET NULL), name, email, topic, message, created_at.

## API

| Метод и адрес | Что делает | Вход |
|---|---|---|
| `GET /api/categories` | категории с числом товаров и минимальной ценой | нет |
| `GET /api/brands` | список брендов для фильтра | нет |
| `GET /api/products` | список; фильтры `category`, `brand`, `min_price`, `max_price`, `q`, `in_stock`, `featured`, `ids`, сортировка `sort` | нет |
| `GET /api/products/{id}` | товар с изображениями и характеристиками; нет – 404 | нет |
| `GET /api/compare?ids=1,2,3` | таблица сравнения с лучшими значениями; разные категории – 400 | нет |
| `POST /api/auth/register` | регистрация `{name, email, password}`; e-mail занят – 409 | нет |
| `POST /api/auth/login` | вход `{email, password}`; ошибка – 401 | нет |
| `POST /api/auth/logout` | выход | нет |
| `GET /api/auth/status` | вошёл ли пользователь (для меню) | нет |
| `GET /api/auth/me` | данные пользователя | да |
| `GET /api/comparisons` | мои сохранённые сравнения | да |
| `POST /api/comparisons` | сохранить `{name, product_ids}` (2–3 товара одной категории) | да |
| `DELETE /api/comparisons/{id}` | удалить своё сравнение; чужое – 404 | да |
| `GET /api/orders` | мои заказы с составом | да |
| `POST /api/orders` | оформить заказ; не хватает на складе – 409, адрес дальше 40 км – 400 | да |
| `POST /api/feedback` | сообщение обратной связи | нет |

Неверные данные: 400 или 422 с понятным текстом на русском; без входа – 401; несуществующий адрес API – 404.

## Безопасность

- **Пароли:** `bcrypt.hashpw` со случайной солью (`app/security.py`), проверка `bcrypt.checkpw`.
- **SQL:** значения всегда передаются отдельно от текста запроса (`?`). Порядок сортировки берётся только из словаря `SORT_ORDERS`, список `IN (?, ?, ?)` собирается из знаков `?`, а не из значений.
- **Права:** обработчики заказов, сравнений и профиля проверяют сессию на сервере (`current_user_id`), запросы всегда содержат `AND user_id = ?`.
- **Сессия:** подписанная cookie (`SessionMiddleware` с `SECRET_KEY`), `HttpOnly`, `SameSite=Lax`, на хостинге `Secure`.
- **Деньги и остатки:** сумму заказа сервер считает по ценам из базы, стоимость доставки – по координатам; остаток уменьшается в той же транзакции, что и создание заказа.

## Размещение в интернете с HTTPS (Render)

1. Создайте на GitHub репозиторий и загрузите в него **содержимое папки `pr3-pr4-server`** (в корне репозитория должны оказаться `Dockerfile`, `app`, `static`).
2. На https://render.com: **New → Blueprint**, выберите репозиторий – Render прочитает `render.yaml`.
   Либо **New → Web Service**, Runtime: Docker, Instance: Free.
3. В разделе Environment задайте `DEMO_USER_PASSWORD` (остальное задаст `render.yaml`; при ручной настройке добавьте `SECRET_KEY` и `COOKIE_SECURE=true`).
4. Через несколько минут сайт откроется по адресу `https://имя.onrender.com`. Сертификат HTTPS Render выдаёт автоматически.
5. Впишите адрес в начало этого README.

На бесплатном тарифе сервис засыпает через 15 минут без запросов (первое открытие – до минуты), а диск временный: после перезапуска база создаётся заново, тестовый пользователь восстанавливается из переменных окружения.
