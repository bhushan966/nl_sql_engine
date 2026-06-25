"""
database.py
-----------
- Creates SQLite database with e-commerce schema
- Seeds realistic data (50+ rows per table)
- Executes SQL queries safely (read-only)
"""

import sqlite3
import random
from datetime import datetime, timedelta
from pathlib import Path

DB_PATH = "ecommerce.db"

# ─────────────────────────────────────────────
# SCHEMA (shared with llm.py for prompt context)
# ─────────────────────────────────────────────

SCHEMA = """
Tables in the database:

1. customers (customer_id, name, email, city, country, created_at)
2. products (product_id, name, category, price, stock_quantity, created_at)
3. orders (order_id, customer_id, product_id, quantity, order_total, status, order_date)

Relationships:
- orders.customer_id → customers.customer_id
- orders.product_id → products.product_id

Column details:
- customers.city: city name (e.g. Mumbai, Delhi, Bangalore)
- customers.country: country name (e.g. India, USA)
- products.category: Electronics, Clothing, Books, Home, Sports
- products.stock_quantity: integer, 0 means out of stock
- orders.status: pending, shipped, delivered, cancelled
- orders.order_total: total price in INR
- orders.order_date: date string YYYY-MM-DD
"""


# ─────────────────────────────────────────────
# SETUP & SEED
# ─────────────────────────────────────────────

def create_and_seed_db():
    """Creates the SQLite DB and seeds it with realistic data."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Create tables
    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS customers (
            customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            city TEXT NOT NULL,
            country TEXT NOT NULL,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS products (
            product_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL,
            stock_quantity INTEGER NOT NULL,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            order_total REAL NOT NULL,
            status TEXT NOT NULL,
            order_date TEXT NOT NULL,
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
            FOREIGN KEY (product_id) REFERENCES products(product_id)
        );
    """)

    # Only seed if empty
    if cursor.execute("SELECT COUNT(*) FROM customers").fetchone()[0] > 0:
        conn.close()
        return

    # Seed customers (60 rows)
    first_names = ["Aarav", "Priya", "Rohit", "Sneha", "Vikram", "Ananya", "Karan",
                   "Divya", "Arjun", "Pooja", "Rahul", "Meera", "Nikhil", "Kavya",
                   "Amit", "Shreya", "Raj", "Nisha", "Aditya", "Riya"]
    last_names = ["Sharma", "Patel", "Singh", "Gupta", "Kumar", "Mehta", "Joshi",
                  "Nair", "Reddy", "Iyer", "Das", "Chatterjee", "Rao", "Malhotra"]
    cities = ["Mumbai", "Delhi", "Bangalore", "Chennai", "Hyderabad", "Pune",
              "Kolkata", "Ahmedabad", "Jaipur", "Surat"]
    countries = ["India"] * 8 + ["USA", "UK"]

    customers = []
    for i in range(1, 61):
        name = f"{random.choice(first_names)} {random.choice(last_names)}"
        email = f"user{i}@example.com"
        city = random.choice(cities)
        country = random.choice(countries)
        days_ago = random.randint(30, 730)
        created_at = (datetime.now() - timedelta(days=days_ago)).strftime("%Y-%m-%d")
        customers.append((name, email, city, country, created_at))

    cursor.executemany(
        "INSERT INTO customers (name, email, city, country, created_at) VALUES (?,?,?,?,?)",
        customers
    )

    # Seed products (50 rows)
    product_data = [
        ("iPhone 15", "Electronics", 79999, random.randint(0, 50)),
        ("Samsung Galaxy S24", "Electronics", 69999, random.randint(0, 50)),
        ("Sony Headphones", "Electronics", 12999, random.randint(0, 100)),
        ("MacBook Pro", "Electronics", 149999, random.randint(0, 20)),
        ("Dell Laptop", "Electronics", 55999, random.randint(0, 30)),
        ("iPad Air", "Electronics", 54999, random.randint(0, 25)),
        ("Kindle Paperwhite", "Electronics", 9999, random.randint(0, 60)),
        ("Smart Watch", "Electronics", 15999, random.randint(0, 40)),
        ("Bluetooth Speaker", "Electronics", 3999, random.randint(0, 80)),
        ("Gaming Mouse", "Electronics", 2499, random.randint(0, 90)),
        ("Python Crash Course", "Books", 499, random.randint(0, 200)),
        ("Atomic Habits", "Books", 399, random.randint(0, 200)),
        ("Deep Learning Book", "Books", 799, random.randint(0, 150)),
        ("Clean Code", "Books", 599, random.randint(0, 120)),
        ("The Alchemist", "Books", 299, random.randint(0, 300)),
        ("Data Science Handbook", "Books", 699, random.randint(0, 100)),
        ("Nike Running Shoes", "Sports", 4999, random.randint(0, 60)),
        ("Cricket Bat", "Sports", 1499, random.randint(0, 80)),
        ("Yoga Mat", "Sports", 799, random.randint(0, 100)),
        ("Dumbbells Set", "Sports", 2999, random.randint(0, 40)),
        ("Football", "Sports", 599, random.randint(0, 120)),
        ("Badminton Racket", "Sports", 899, random.randint(0, 90)),
        ("Swimming Goggles", "Sports", 499, random.randint(0, 70)),
        ("Treadmill", "Sports", 24999, random.randint(0, 15)),
        ("Men's T-Shirt", "Clothing", 599, random.randint(0, 200)),
        ("Women's Kurta", "Clothing", 899, random.randint(0, 150)),
        ("Jeans", "Clothing", 1299, random.randint(0, 120)),
        ("Winter Jacket", "Clothing", 2499, random.randint(0, 80)),
        ("Saree", "Clothing", 1999, random.randint(0, 100)),
        ("Formal Shirt", "Clothing", 999, random.randint(0, 130)),
        ("Coffee Maker", "Home", 3499, random.randint(0, 45)),
        ("Air Purifier", "Home", 8999, random.randint(0, 30)),
        ("Rice Cooker", "Home", 1999, random.randint(0, 55)),
        ("Vacuum Cleaner", "Home", 5999, random.randint(0, 25)),
        ("Mixer Grinder", "Home", 2499, random.randint(0, 60)),
        ("Water Purifier", "Home", 11999, random.randint(0, 35)),
        ("LED Lamp", "Home", 799, random.randint(0, 150)),
        ("Pressure Cooker", "Home", 1499, random.randint(0, 70)),
        ("Wall Clock", "Home", 499, random.randint(0, 200)),
        ("Bedsheet Set", "Home", 899, random.randint(0, 90)),
        ("Sunglasses", "Clothing", 699, random.randint(0, 110)),
        ("Backpack", "Clothing", 1299, random.randint(0, 85)),
        ("Running Shorts", "Sports", 399, random.randint(0, 160)),
        ("Protein Powder", "Sports", 1999, random.randint(0, 75)),
        ("Chess Set", "Home", 699, random.randint(0, 50)),
        ("Table Fan", "Home", 1299, random.randint(0, 65)),
        ("Notebook Pack", "Books", 199, random.randint(0, 400)),
        ("Pen Drive 64GB", "Electronics", 799, random.randint(0, 200)),
        ("HDMI Cable", "Electronics", 299, random.randint(0, 300)),
        ("Power Bank", "Electronics", 1499, random.randint(0, 150)),
    ]

    created_at = datetime.now().strftime("%Y-%m-%d")
    cursor.executemany(
        "INSERT INTO products (name, category, price, stock_quantity, created_at) VALUES (?,?,?,?,?)",
        [(p[0], p[1], p[2], p[3], created_at) for p in product_data]
    )

    # Seed orders (150 rows)
    statuses = ["pending", "shipped", "delivered", "delivered", "delivered", "cancelled"]
    orders = []
    for _ in range(150):
        customer_id = random.randint(1, 60)
        product_id = random.randint(1, 50)
        quantity = random.randint(1, 5)
        price = product_data[product_id - 1][2]
        order_total = round(price * quantity, 2)
        status = random.choice(statuses)
        days_ago = random.randint(1, 180)
        order_date = (datetime.now() - timedelta(days=days_ago)).strftime("%Y-%m-%d")
        orders.append((customer_id, product_id, quantity, order_total, status, order_date))

    cursor.executemany(
        "INSERT INTO orders (customer_id, product_id, quantity, order_total, status, order_date) VALUES (?,?,?,?,?,?)",
        orders
    )

    conn.commit()
    conn.close()
    print(f"[INFO] Database seeded successfully at {DB_PATH}")


# ─────────────────────────────────────────────
# QUERY EXECUTION
# ─────────────────────────────────────────────

BLOCKED_KEYWORDS = ["INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "TRUNCATE", "CREATE", "REPLACE"]


def is_mutation_query(sql: str) -> bool:
    """Returns True if the SQL contains write/mutation operations."""
    sql_upper = sql.upper().strip()
    return any(sql_upper.startswith(kw) or f" {kw} " in sql_upper for kw in BLOCKED_KEYWORDS)


def execute_query(sql: str) -> dict:
    """
    Executes a SELECT query against the SQLite DB.
    Returns: { columns, rows, row_count, error }
    """
    if is_mutation_query(sql):
        return {
            "columns": [],
            "rows": [],
            "row_count": 0,
            "error": "⛔ Mutation queries (INSERT, UPDATE, DELETE, DROP, etc.) are not permitted. Only SELECT queries are allowed."
        }

    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(sql)
        rows = cursor.fetchall()
        columns = [description[0] for description in cursor.description] if cursor.description else []
        conn.close()

        return {
            "columns": columns,
            "rows": [list(row) for row in rows],
            "row_count": len(rows),
            "error": None
        }

    except sqlite3.OperationalError as e:
        error_msg = str(e)
        if "no such table" in error_msg:
            table = error_msg.split("no such table:")[-1].strip()
            return {"columns": [], "rows": [], "row_count": 0,
                    "error": f"❌ Table '{table}' does not exist. Available tables: customers, products, orders"}
        elif "no such column" in error_msg:
            col = error_msg.split("no such column:")[-1].strip()
            return {"columns": [], "rows": [], "row_count": 0,
                    "error": f"❌ Column '{col}' does not exist. Please check the schema."}
        else:
            return {"columns": [], "rows": [], "row_count": 0,
                    "error": f"❌ Database error: {error_msg}"}

    except Exception as e:
        return {"columns": [], "rows": [], "row_count": 0,
                "error": f"❌ Unexpected error: {str(e)}"}


def get_schema_info() -> dict:
    """Returns actual table and column info from the DB for schema explorer."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
    tables = [row[0] for row in cursor.fetchall()]

    schema_info = {}
    for table in tables:
        cursor.execute(f"PRAGMA table_info({table})")
        columns = [{"name": row[1], "type": row[2]} for row in cursor.fetchall()]
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        count = cursor.fetchone()[0]
        schema_info[table] = {"columns": columns, "row_count": count}

    conn.close()
    return schema_info


# Initialize DB on import
create_and_seed_db()
