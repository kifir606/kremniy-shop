import sqlite3
from typing import Iterator

from .config import DATABASE_PATH, DEMO_USER_EMAIL, DEMO_USER_PASSWORD
from .security import hash_password
from .seed_data import CATEGORIES, PRODUCTS, SPECS, VIEWS

SCHEMA = """
CREATE TABLE IF NOT EXISTS categories (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    slug     TEXT    NOT NULL UNIQUE,
    name     TEXT    NOT NULL,
    name_one TEXT    NOT NULL,
    position INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS spec_definitions (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    category_id INTEGER NOT NULL REFERENCES categories (id),
    key         TEXT    NOT NULL,
    label       TEXT    NOT NULL,
    unit        TEXT    NOT NULL DEFAULT '',
    better      TEXT    CHECK (better IN ('max', 'min')),
    position    INTEGER NOT NULL,
    UNIQUE (category_id, key)
);

CREATE TABLE IF NOT EXISTS products (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    category_id       INTEGER NOT NULL REFERENCES categories (id),
    slug              TEXT    NOT NULL UNIQUE,
    name              TEXT    NOT NULL,
    brand             TEXT    NOT NULL,
    price             INTEGER NOT NULL CHECK (price > 0),
    stock             INTEGER NOT NULL CHECK (stock >= 0),
    image             TEXT    NOT NULL,
    short_description TEXT    NOT NULL,
    description       TEXT    NOT NULL,
    is_featured       INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS product_images (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER NOT NULL REFERENCES products (id) ON DELETE CASCADE,
    position   INTEGER NOT NULL,
    path       TEXT    NOT NULL,
    view       TEXT    NOT NULL
);

CREATE TABLE IF NOT EXISTS product_specs (
    product_id INTEGER NOT NULL REFERENCES products (id) ON DELETE CASCADE,
    spec_id    INTEGER NOT NULL REFERENCES spec_definitions (id),
    value_num  REAL,
    value_text TEXT,
    PRIMARY KEY (product_id, spec_id),
    CHECK (value_num IS NOT NULL OR value_text IS NOT NULL)
);

CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT    NOT NULL,
    email         TEXT    NOT NULL UNIQUE,
    password_hash TEXT    NOT NULL,
    created_at    TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS comparisons (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id     INTEGER NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    category_id INTEGER NOT NULL REFERENCES categories (id),
    name        TEXT    NOT NULL,
    created_at  TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS comparison_items (
    comparison_id INTEGER NOT NULL REFERENCES comparisons (id) ON DELETE CASCADE,
    product_id    INTEGER NOT NULL REFERENCES products (id),
    position      INTEGER NOT NULL,
    PRIMARY KEY (comparison_id, product_id)
);

CREATE TABLE IF NOT EXISTS orders (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    status          TEXT    NOT NULL DEFAULT 'Принят',
    customer_name   TEXT    NOT NULL,
    phone           TEXT    NOT NULL,
    delivery_method TEXT    NOT NULL CHECK (delivery_method IN ('pickup', 'courier')),
    address         TEXT,
    distance_km     REAL,
    delivery_cost   INTEGER NOT NULL CHECK (delivery_cost >= 0),
    items_total     INTEGER NOT NULL CHECK (items_total > 0),
    total           INTEGER NOT NULL,
    comment         TEXT    NOT NULL DEFAULT '',
    created_at      TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS order_items (
    order_id   INTEGER NOT NULL REFERENCES orders (id) ON DELETE CASCADE,
    product_id INTEGER NOT NULL REFERENCES products (id),
    quantity   INTEGER NOT NULL CHECK (quantity BETWEEN 1 AND 5),
    price      INTEGER NOT NULL,
    PRIMARY KEY (order_id, product_id)
);

CREATE TABLE IF NOT EXISTS feedback (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id    INTEGER REFERENCES users (id) ON DELETE SET NULL,
    name       TEXT    NOT NULL,
    email      TEXT    NOT NULL,
    topic      TEXT    NOT NULL,
    message    TEXT    NOT NULL,
    created_at TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""


def connect() -> sqlite3.Connection:
    connection = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def get_db() -> Iterator[sqlite3.Connection]:
    connection = connect()
    try:
        yield connection
    finally:
        connection.close()


def seed(connection: sqlite3.Connection) -> None:
    category_ids = {}
    for position, (slug, name, name_one) in enumerate(CATEGORIES, start=1):
        cursor = connection.execute(
            "INSERT INTO categories (slug, name, name_one, position) VALUES (?, ?, ?, ?)",
            (slug, name, name_one, position),
        )
        category_ids[slug] = cursor.lastrowid

    spec_ids = {}
    for slug, rows in SPECS.items():
        for position, (key, label, unit, better) in enumerate(rows, start=1):
            cursor = connection.execute(
                "INSERT INTO spec_definitions (category_id, key, label, unit, better, position) VALUES (?, ?, ?, ?, ?, ?)",
                (category_ids[slug], key, label, unit, better, position),
            )
            spec_ids[(slug, key)] = cursor.lastrowid

    for product in PRODUCTS:
        cursor = connection.execute(
            """
            INSERT INTO products (category_id, slug, name, brand, price, stock, image, short_description,
                                  description, is_featured)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (category_ids[product["category"]], product["slug"], product["name"], product["brand"], product["price"],
             product["stock"], product["image"], product["short"], product["description"], int(product["featured"])),
        )
        product_id = cursor.lastrowid
        connection.executemany(
            "INSERT INTO product_images (product_id, position, path, view) VALUES (?, ?, ?, ?)",
            [(product_id, position, path, view)
             for position, (path, view) in enumerate(zip(product["images"], VIEWS), start=1)],
        )
        connection.executemany(
            "INSERT INTO product_specs (product_id, spec_id, value_num, value_text) VALUES (?, ?, ?, ?)",
            [
                (product_id, spec_ids[(product["category"], key)],
                 value if isinstance(value, (int, float)) else None,
                 value if isinstance(value, str) else None)
                for key, value in product["specs"].items() if value is not None
            ],
        )


def create_demo_user(connection: sqlite3.Connection) -> None:
    if not DEMO_USER_EMAIL or not DEMO_USER_PASSWORD:
        return
    connection.execute(
        "INSERT OR IGNORE INTO users (name, email, password_hash) VALUES (?, ?, ?)",
        ("Тестовый покупатель", DEMO_USER_EMAIL, hash_password(DEMO_USER_PASSWORD)),
    )


def init_db() -> None:
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = connect()
    try:
        connection.executescript(SCHEMA)
        if connection.execute("SELECT COUNT(*) FROM products").fetchone()[0] == 0:
            seed(connection)
        create_demo_user(connection)
        connection.commit()
    finally:
        connection.close()
