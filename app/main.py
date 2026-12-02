import re
import sqlite3
from contextlib import asynccontextmanager
from typing import List, Literal, Optional

from fastapi import Depends, FastAPI, HTTPException, Query, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator
from starlette.middleware.sessions import SessionMiddleware

from . import config
from .compare import build_comparison
from .database import get_db, init_db
from .delivery import MAX_DISTANCE_KM, delivery_cost, distance_km
from .security import hash_password, verify_password
from .seed_data import format_value

EMAIL_PATTERN = r"^[^\s@]+@[^\s@]+\.[^\s@]{2,}$"
PHONE_PATTERN = r"^(\+7|8)[\s-]?\(?\d{3}\)?[\s-]?\d{3}[\s-]?\d{2}[\s-]?\d{2}$"
IDS_PATTERN = re.compile(r"^\d{1,6}(,\d{1,6}){0,2}$")
TAG_KEYS = {"laptops": ["screen", "cpu", "ram"], "monitors": ["diagonal", "resolution", "refresh"],
            "desktops": ["cpu", "gpu", "ram"]}
MAX_PER_ITEM = 5


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Кремний – магазин компьютерной техники", lifespan=lifespan)
app.add_middleware(
    SessionMiddleware,
    secret_key=config.SECRET_KEY,
    max_age=config.SESSION_DAYS * 24 * 60 * 60,
    same_site="lax",
    https_only=config.COOKIE_SECURE,
)

FIELD_NAMES = {
    "name": "имя или название", "email": "e-mail", "password": "пароль", "topic": "тема", "message": "сообщение",
    "customer_name": "имя получателя", "phone": "телефон", "delivery_method": "способ получения",
    "address": "адрес", "lat": "координаты адреса", "lon": "координаты адреса", "comment": "комментарий",
    "items": "состав заказа", "quantity": "количество", "product_id": "товар", "product_ids": "товары для сравнения",
    "min_price": "цена от", "max_price": "цена до", "q": "поиск", "sort": "сортировка", "category": "категория",
    "brand": "бренд", "ids": "список товаров",
}


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, error: RequestValidationError):
    field = str(error.errors()[0]["loc"][-1])
    return JSONResponse(
        status_code=422,
        content={"detail": f"Проверьте поле «{FIELD_NAMES.get(field, field)}»: значение заполнено неверно."},
    )


class RegisterIn(BaseModel):
    name: str = Field(min_length=2, max_length=50)
    email: str = Field(pattern=EMAIL_PATTERN, max_length=100)
    password: str = Field(min_length=8, max_length=64)

    @field_validator("password")
    @classmethod
    def password_rules(cls, value: str) -> str:
        if not any(ch.isalpha() for ch in value) or not any(ch.isdigit() for ch in value):
            raise ValueError("Нужна хотя бы одна буква и одна цифра")
        if len(value.encode("utf-8")) > 72:
            raise ValueError("Пароль слишком длинный")
        return value


class LoginIn(BaseModel):
    email: str = Field(max_length=100)
    password: str = Field(max_length=64)


class ComparisonIn(BaseModel):
    name: str = Field(min_length=2, max_length=60)
    product_ids: List[int] = Field(min_length=2, max_length=3)


class OrderItemIn(BaseModel):
    product_id: int
    quantity: int = Field(ge=1, le=MAX_PER_ITEM)


class OrderIn(BaseModel):
    customer_name: str = Field(min_length=2, max_length=50)
    phone: str = Field(pattern=PHONE_PATTERN, max_length=20)
    delivery_method: Literal["pickup", "courier"]
    address: Optional[str] = Field(None, max_length=200)
    lat: Optional[float] = Field(None, ge=-90, le=90)
    lon: Optional[float] = Field(None, ge=-180, le=180)
    comment: str = Field("", max_length=500)
    items: List[OrderItemIn] = Field(min_length=1, max_length=24)


class FeedbackIn(BaseModel):
    name: str = Field(min_length=2, max_length=50)
    email: str = Field(pattern=EMAIL_PATTERN, max_length=100)
    topic: str = Field(min_length=1, max_length=50)
    message: str = Field(min_length=10, max_length=1000)


PRODUCT_COLUMNS = """
    p.id, c.slug AS category, c.name_one AS category_name, c.name AS category_plural, p.slug, p.name, p.brand,
    p.price, p.stock, p.image, p.short_description AS short, p.description, p.is_featured
"""
PRODUCT_FROM = "FROM products p JOIN categories c ON c.id = p.category_id"
SORT_ORDERS = {
    "default": "c.position, p.id",
    "price_asc": "p.price ASC, p.id",
    "price_desc": "p.price DESC, p.id",
    "name": "p.name COLLATE NOCASE",
}


def spec_value(row: sqlite3.Row):
    if row["value_num"] is None:
        return row["value_text"]
    number = row["value_num"]
    return int(number) if float(number).is_integer() else number


def spec_definitions(db: sqlite3.Connection, category: str) -> List[dict]:
    rows = db.execute(
        """
        SELECT s.key, s.label, s.unit, s.better
        FROM spec_definitions s JOIN categories c ON c.id = s.category_id
        WHERE c.slug = ?
        ORDER BY s.position
        """,
        (category,),
    ).fetchall()
    return [dict(row) for row in rows]


def load_products(db: sqlite3.Connection, where: str = "", params: tuple = (), order: str = "c.position, p.id") -> List[dict]:
    rows = db.execute(f"SELECT {PRODUCT_COLUMNS} {PRODUCT_FROM} {where} ORDER BY {order}", params).fetchall()
    products = [dict(row, is_featured=bool(row["is_featured"]), specs={}, tags=[]) for row in rows]
    if not products:
        return products
    by_id = {product["id"]: product for product in products}
    placeholders = ", ".join("?" for _ in by_id)
    spec_rows = db.execute(
        f"""
        SELECT ps.product_id, s.key, s.unit, ps.value_num, ps.value_text
        FROM product_specs ps JOIN spec_definitions s ON s.id = ps.spec_id
        WHERE ps.product_id IN ({placeholders})
        """,
        tuple(by_id),
    ).fetchall()
    units = {}
    for row in spec_rows:
        by_id[row["product_id"]]["specs"][row["key"]] = spec_value(row)
        units[row["key"]] = row["unit"]
    for product in products:
        for key in TAG_KEYS[product["category"]]:
            text = format_value(product["specs"].get(key), units.get(key, ""))
            product["tags"].append(f"{text} ОЗУ" if key == "ram" else text)
    return products


def parse_ids(raw: str) -> List[int]:
    if not IDS_PATTERN.match(raw):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Укажите от 1 до 3 номеров товаров через запятую")
    ids = [int(part) for part in raw.split(",")]
    if len(set(ids)) != len(ids):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Один товар указан дважды")
    return ids


def products_by_ids(db: sqlite3.Connection, ids: List[int]) -> List[dict]:
    placeholders = ", ".join("?" for _ in ids)
    found = {product["id"]: product for product in load_products(db, f"WHERE p.id IN ({placeholders})", tuple(ids))}
    missing = [str(product_id) for product_id in ids if product_id not in found]
    if missing:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"Товаров с номерами {', '.join(missing)} нет в каталоге")
    return [found[product_id] for product_id in ids]


def current_user_id(request: Request) -> int:
    user_id = request.session.get("user_id")
    if user_id is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Войдите в личный кабинет")
    return user_id


def user_to_dict(row: sqlite3.Row) -> dict:
    return {"id": row["id"], "name": row["name"], "email": row["email"], "created_at": row["created_at"]}


@app.get("/api/categories")
def list_categories(db: sqlite3.Connection = Depends(get_db)):
    rows = db.execute(
        """
        SELECT c.slug, c.name, c.name_one, COUNT(p.id) AS product_count, MIN(p.price) AS min_price,
               (SELECT image FROM products f WHERE f.category_id = c.id ORDER BY f.is_featured DESC, f.price DESC LIMIT 1)
                   AS image
        FROM categories c LEFT JOIN products p ON p.category_id = c.id
        GROUP BY c.id
        ORDER BY c.position
        """
    ).fetchall()
    return [dict(row) for row in rows]


@app.get("/api/brands")
def list_brands(db: sqlite3.Connection = Depends(get_db)):
    return [row["brand"] for row in db.execute("SELECT DISTINCT brand FROM products ORDER BY brand COLLATE NOCASE")]


@app.get("/api/products")
def list_products(
    category: Optional[str] = Query(None, max_length=20),
    brand: Optional[str] = Query(None, max_length=30),
    min_price: Optional[int] = Query(None, ge=0, le=1_000_000),
    max_price: Optional[int] = Query(None, ge=0, le=1_000_000),
    q: Optional[str] = Query(None, max_length=50),
    in_stock: bool = False,
    featured: bool = False,
    ids: Optional[str] = Query(None, max_length=60),
    sort: Literal["default", "price_asc", "price_desc", "name"] = "default",
    db: sqlite3.Connection = Depends(get_db),
):
    if min_price is not None and max_price is not None and min_price > max_price:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Цена «от» больше цены «до»")
    conditions, params = [], []
    if category:
        conditions.append("c.slug = ?")
        params.append(category)
    if brand:
        conditions.append("p.brand = ?")
        params.append(brand)
    if min_price is not None:
        conditions.append("p.price >= ?")
        params.append(min_price)
    if max_price is not None:
        conditions.append("p.price <= ?")
        params.append(max_price)
    if q:
        conditions.append("p.name LIKE ?")
        params.append(f"%{q.strip()}%")
    if in_stock:
        conditions.append("p.stock > 0")
    if featured:
        conditions.append("p.is_featured = 1")
    if ids:
        id_list = [int(part) for part in ids.split(",") if part.isdigit()][:30]
        conditions.append(f"p.id IN ({', '.join('?' for _ in id_list) or 'NULL'})")
        params.extend(id_list)
    where = "WHERE " + " AND ".join(conditions) if conditions else ""
    return load_products(db, where, tuple(params), SORT_ORDERS[sort])


@app.get("/api/products/{product_id}")
def get_product(product_id: int, db: sqlite3.Connection = Depends(get_db)):
    products = load_products(db, "WHERE p.id = ?", (product_id,))
    if not products:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Товар не найден")
    product = products[0]
    images = db.execute(
        "SELECT path, view FROM product_images WHERE product_id = ? ORDER BY position", (product_id,)
    ).fetchall()
    product["images"] = [row["path"] for row in images]
    product["spec_rows"] = [
        {"key": spec["key"], "label": spec["label"],
         "value": format_value(product["specs"].get(spec["key"]), spec["unit"])}
        for spec in spec_definitions(db, product["category"])
    ]
    return product


@app.get("/api/compare")
def compare_products(ids: str = Query(..., max_length=60), db: sqlite3.Connection = Depends(get_db)):
    products = products_by_ids(db, parse_ids(ids))
    if len({product["category"] for product in products}) > 1:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Сравнивать можно только товары одной категории")
    category = products[0]["category"]
    return {
        "category": category,
        "category_name": products[0]["category_plural"],
        "products": products,
        "rows": build_comparison(products, spec_definitions(db, category)),
    }


@app.post("/api/auth/register", status_code=status.HTTP_201_CREATED)
def register(data: RegisterIn, request: Request, db: sqlite3.Connection = Depends(get_db)):
    email = data.email.strip().lower()
    if db.execute("SELECT 1 FROM users WHERE email = ?", (email,)).fetchone():
        raise HTTPException(status.HTTP_409_CONFLICT, "Пользователь с таким e-mail уже зарегистрирован")
    cursor = db.execute(
        "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
        (data.name.strip(), email, hash_password(data.password)),
    )
    db.commit()
    request.session["user_id"] = cursor.lastrowid
    return user_to_dict(db.execute("SELECT * FROM users WHERE id = ?", (cursor.lastrowid,)).fetchone())


@app.post("/api/auth/login")
def login(data: LoginIn, request: Request, db: sqlite3.Connection = Depends(get_db)):
    user = db.execute("SELECT * FROM users WHERE email = ?", (data.email.strip().lower(),)).fetchone()
    if user is None or not verify_password(data.password, user["password_hash"]):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Неверный e-mail или пароль")
    request.session["user_id"] = user["id"]
    return user_to_dict(user)


@app.post("/api/auth/logout")
def logout(request: Request):
    request.session.clear()
    return {"ok": True}


@app.get("/api/auth/status")
def auth_status(request: Request, db: sqlite3.Connection = Depends(get_db)):
    user_id = request.session.get("user_id")
    user = db.execute("SELECT name FROM users WHERE id = ?", (user_id,)).fetchone() if user_id else None
    return {"authenticated": user is not None, "name": user["name"] if user else None}


@app.get("/api/auth/me")
def me(user_id: int = Depends(current_user_id), db: sqlite3.Connection = Depends(get_db)):
    user = db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Войдите в личный кабинет")
    return user_to_dict(user)


@app.get("/api/comparisons")
def list_comparisons(user_id: int = Depends(current_user_id), db: sqlite3.Connection = Depends(get_db)):
    comparisons = db.execute(
        """
        SELECT cmp.id, cmp.name, cmp.created_at, c.name AS category_name
        FROM comparisons cmp JOIN categories c ON c.id = cmp.category_id
        WHERE cmp.user_id = ?
        ORDER BY cmp.created_at DESC, cmp.id DESC
        """,
        (user_id,),
    ).fetchall()
    result = []
    for comparison in comparisons:
        items = db.execute(
            """
            SELECT p.id, p.name, p.price FROM comparison_items ci JOIN products p ON p.id = ci.product_id
            WHERE ci.comparison_id = ? ORDER BY ci.position
            """,
            (comparison["id"],),
        ).fetchall()
        result.append(dict(comparison, products=[dict(item) for item in items]))
    return result


@app.post("/api/comparisons", status_code=status.HTTP_201_CREATED)
def create_comparison(data: ComparisonIn, user_id: int = Depends(current_user_id),
                      db: sqlite3.Connection = Depends(get_db)):
    if len(set(data.product_ids)) != len(data.product_ids):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Один товар указан дважды")
    products = products_by_ids(db, data.product_ids)
    if len({product["category"] for product in products}) > 1:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Сравнивать можно только товары одной категории")
    category_id = db.execute("SELECT id FROM categories WHERE slug = ?", (products[0]["category"],)).fetchone()["id"]
    with db:
        cursor = db.execute(
            "INSERT INTO comparisons (user_id, category_id, name) VALUES (?, ?, ?)",
            (user_id, category_id, data.name.strip()),
        )
        db.executemany(
            "INSERT INTO comparison_items (comparison_id, product_id, position) VALUES (?, ?, ?)",
            [(cursor.lastrowid, product_id, position) for position, product_id in enumerate(data.product_ids, start=1)],
        )
    return {"id": cursor.lastrowid}


@app.delete("/api/comparisons/{comparison_id}")
def delete_comparison(comparison_id: int, user_id: int = Depends(current_user_id),
                      db: sqlite3.Connection = Depends(get_db)):
    cursor = db.execute("DELETE FROM comparisons WHERE id = ? AND user_id = ?", (comparison_id, user_id))
    db.commit()
    if cursor.rowcount == 0:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Сравнение не найдено")
    return {"ok": True}


@app.get("/api/orders")
def list_orders(user_id: int = Depends(current_user_id), db: sqlite3.Connection = Depends(get_db)):
    orders = db.execute(
        "SELECT * FROM orders WHERE user_id = ? ORDER BY created_at DESC, id DESC", (user_id,)
    ).fetchall()
    result = []
    for order in orders:
        items = db.execute(
            """
            SELECT p.id, p.name, oi.quantity, oi.price FROM order_items oi JOIN products p ON p.id = oi.product_id
            WHERE oi.order_id = ? ORDER BY p.name
            """,
            (order["id"],),
        ).fetchall()
        result.append(dict(order, items=[dict(item) for item in items]))
    return result


@app.post("/api/orders", status_code=status.HTTP_201_CREATED)
def create_order(data: OrderIn, user_id: int = Depends(current_user_id), db: sqlite3.Connection = Depends(get_db)):
    ids = [item.product_id for item in data.items]
    if len(set(ids)) != len(ids):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Один товар указан в заказе дважды")
    products = {product["id"]: product for product in products_by_ids(db, ids)}
    for item in data.items:
        product = products[item.product_id]
        if product["stock"] < item.quantity:
            raise HTTPException(
                status.HTTP_409_CONFLICT,
                f"Товара «{product['name']}» недостаточно на складе: доступно {product['stock']} шт.",
            )
    items_total = sum(products[item.product_id]["price"] * item.quantity for item in data.items)

    address, distance, cost = None, None, 0
    if data.delivery_method == "courier":
        if not data.address or len(data.address.strip()) < 5 or data.lat is None or data.lon is None:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Для доставки курьером укажите и проверьте адрес")
        address = data.address.strip()
        distance = round(distance_km(data.lat, data.lon), 1)
        cost = delivery_cost(distance, items_total)
        if cost is None:
            raise HTTPException(status.HTTP_400_BAD_REQUEST,
                                f"Адрес дальше {MAX_DISTANCE_KM} км от магазина – выберите самовывоз")

    with db:
        cursor = db.execute(
            """
            INSERT INTO orders (user_id, customer_name, phone, delivery_method, address, distance_km, delivery_cost,
                                items_total, total, comment)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (user_id, data.customer_name.strip(), data.phone.strip(), data.delivery_method, address, distance, cost,
             items_total, items_total + cost, data.comment.strip()),
        )
        order_id = cursor.lastrowid
        for item in data.items:
            updated = db.execute(
                "UPDATE products SET stock = stock - ? WHERE id = ? AND stock >= ?",
                (item.quantity, item.product_id, item.quantity),
            )
            if updated.rowcount == 0:
                raise HTTPException(status.HTTP_409_CONFLICT, "Товар закончился, пока оформлялся заказ")
            db.execute(
                "INSERT INTO order_items (order_id, product_id, quantity, price) VALUES (?, ?, ?, ?)",
                (order_id, item.product_id, item.quantity, products[item.product_id]["price"]),
            )
    return {"id": order_id, "items_total": items_total, "delivery_cost": cost, "total": items_total + cost}


@app.post("/api/feedback", status_code=status.HTTP_201_CREATED)
def send_feedback(data: FeedbackIn, request: Request, db: sqlite3.Connection = Depends(get_db)):
    db.execute(
        "INSERT INTO feedback (user_id, name, email, topic, message) VALUES (?, ?, ?, ?, ?)",
        (request.session.get("user_id"), data.name.strip(), data.email.strip().lower(), data.topic,
         data.message.strip()),
    )
    db.commit()
    return {"ok": True}


@app.api_route("/api/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
def unknown_api(path: str):
    raise HTTPException(status.HTTP_404_NOT_FOUND, "Такого адреса в API нет")


app.mount("/", StaticFiles(directory=config.STATIC_DIR, html=True), name="static")
