"""
database.py
-----------
Supports dynamic connections to:
SQL:          SQLite, MySQL, PostgreSQL, MSSQL, Oracle, CockroachDB
Cloud DW:     BigQuery, Snowflake
NoSQL:        MongoDB, DynamoDB, Cassandra, Redis
Search:       Elasticsearch
Graph:        Neo4j
Cloud SQLite: Turso (libSQL)
File:         CSV/Excel
"""

import sqlite3
import random
from datetime import datetime, timedelta
import pandas as pd
import json

# ── Optional drivers (imported dynamically) ──────────────────────────────────

try:
    import pymysql
except ImportError:
    pymysql = None

try:
    import psycopg2
except ImportError:
    psycopg2 = None

try:
    from pymongo import MongoClient
    from bson import ObjectId
except ImportError:
    MongoClient = None
    ObjectId = None

try:
    import pymssql
except ImportError:
    pymssql = None

try:
    import oracledb
except ImportError:
    oracledb = None

try:
    from google.cloud import bigquery
    from google.oauth2 import service_account
except ImportError:
    bigquery = None
    service_account = None

try:
    import snowflake.connector
except ImportError:
    snowflake = None

try:
    from elasticsearch import Elasticsearch
except ImportError:
    Elasticsearch = None

try:
    from neo4j import GraphDatabase
except ImportError:
    GraphDatabase = None

try:
    import redis
except ImportError:
    redis = None

try:
    import boto3
    from boto3.dynamodb.conditions import Key
except ImportError:
    boto3 = None

try:
    from cassandra.cluster import Cluster
    from cassandra.auth import PlainTextAuthProvider
except Exception:      # ← change ImportError to Exception
    Cluster = None

# try:
#     import libsql_experimental as libsql
# except ImportError:
#     libsql = None

DB_PATH = "ecommerce.db"

BLOCKED_KEYWORDS = ["INSERT", "UPDATE", "DELETE", "DROP", "ALTER",
                    "TRUNCATE", "CREATE", "REPLACE", "MERGE"]

# ─────────────────────────────────────────────
# DEFAULT SQLITE SEED
# ─────────────────────────────────────────────

def create_and_seed_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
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
    if cursor.execute("SELECT COUNT(*) FROM customers").fetchone()[0] > 0:
        conn.close()
        return

    first_names = ["Aarav","Priya","Rohit","Sneha","Vikram","Ananya","Karan",
                   "Divya","Arjun","Pooja","Rahul","Meera","Nikhil","Kavya",
                   "Amit","Shreya","Raj","Nisha","Aditya","Riya"]
    last_names  = ["Sharma","Patel","Singh","Gupta","Kumar","Mehta","Joshi",
                   "Nair","Reddy","Iyer","Das","Chatterjee","Rao","Malhotra"]
    cities      = ["Mumbai","Delhi","Bangalore","Chennai","Hyderabad","Pune",
                   "Kolkata","Ahmedabad","Jaipur","Surat"]
    countries   = ["India"]*8 + ["USA","UK"]

    customers = []
    for i in range(1, 61):
        name  = f"{random.choice(first_names)} {random.choice(last_names)}"
        email = f"user{i}@example.com"
        city  = random.choice(cities)
        country = random.choice(countries)
        created_at = (datetime.now() - timedelta(days=random.randint(30,730))).strftime("%Y-%m-%d")
        customers.append((name, email, city, country, created_at))
    cursor.executemany("INSERT INTO customers (name,email,city,country,created_at) VALUES (?,?,?,?,?)", customers)

    product_data = [
        ("iPhone 15","Electronics",79999,random.randint(0,50)),
        ("Samsung Galaxy S24","Electronics",69999,random.randint(0,50)),
        ("Sony Headphones","Electronics",12999,random.randint(0,100)),
        ("MacBook Pro","Electronics",149999,random.randint(0,20)),
        ("Dell Laptop","Electronics",55999,random.randint(0,30)),
        ("iPad Air","Electronics",54999,random.randint(0,25)),
        ("Kindle Paperwhite","Electronics",9999,random.randint(0,60)),
        ("Smart Watch","Electronics",15999,random.randint(0,40)),
        ("Bluetooth Speaker","Electronics",3999,random.randint(0,80)),
        ("Gaming Mouse","Electronics",2499,random.randint(0,90)),
        ("Python Crash Course","Books",499,random.randint(0,200)),
        ("Atomic Habits","Books",399,random.randint(0,200)),
        ("Deep Learning Book","Books",799,random.randint(0,150)),
        ("Clean Code","Books",599,random.randint(0,120)),
        ("The Alchemist","Books",299,random.randint(0,300)),
        ("Data Science Handbook","Books",699,random.randint(0,100)),
        ("Nike Running Shoes","Sports",4999,random.randint(0,60)),
        ("Cricket Bat","Sports",1499,random.randint(0,80)),
        ("Yoga Mat","Sports",799,random.randint(0,100)),
        ("Dumbbells Set","Sports",2999,random.randint(0,40)),
        ("Football","Sports",599,random.randint(0,120)),
        ("Badminton Racket","Sports",899,random.randint(0,90)),
        ("Swimming Goggles","Sports",499,random.randint(0,70)),
        ("Treadmill","Sports",24999,random.randint(0,15)),
        ("Men's T-Shirt","Clothing",599,random.randint(0,200)),
        ("Women's Kurta","Clothing",899,random.randint(0,150)),
        ("Jeans","Clothing",1299,random.randint(0,120)),
        ("Winter Jacket","Clothing",2499,random.randint(0,80)),
        ("Saree","Clothing",1999,random.randint(0,100)),
        ("Formal Shirt","Clothing",999,random.randint(0,130)),
        ("Coffee Maker","Home",3499,random.randint(0,45)),
        ("Air Purifier","Home",8999,random.randint(0,30)),
        ("Rice Cooker","Home",1999,random.randint(0,55)),
        ("Vacuum Cleaner","Home",5999,random.randint(0,25)),
        ("Mixer Grinder","Home",2499,random.randint(0,60)),
        ("Water Purifier","Home",11999,random.randint(0,35)),
        ("LED Lamp","Home",799,random.randint(0,150)),
        ("Pressure Cooker","Home",1499,random.randint(0,70)),
        ("Wall Clock","Home",499,random.randint(0,200)),
        ("Bedsheet Set","Home",899,random.randint(0,90)),
        ("Sunglasses","Clothing",699,random.randint(0,110)),
        ("Backpack","Clothing",1299,random.randint(0,85)),
        ("Running Shorts","Sports",399,random.randint(0,160)),
        ("Protein Powder","Sports",1999,random.randint(0,75)),
        ("Chess Set","Home",699,random.randint(0,50)),
        ("Table Fan","Home",1299,random.randint(0,65)),
        ("Notebook Pack","Books",199,random.randint(0,400)),
        ("Pen Drive 64GB","Electronics",799,random.randint(0,200)),
        ("HDMI Cable","Electronics",299,random.randint(0,300)),
        ("Power Bank","Electronics",1499,random.randint(0,150)),
    ]
    created_at = datetime.now().strftime("%Y-%m-%d")
    cursor.executemany(
        "INSERT INTO products (name,category,price,stock_quantity,created_at) VALUES (?,?,?,?,?)",
        [(p[0],p[1],p[2],p[3],created_at) for p in product_data]
    )

    statuses = ["pending","shipped","delivered","delivered","delivered","cancelled"]
    orders = []
    for _ in range(150):
        cid = random.randint(1,60)
        pid = random.randint(1,50)
        qty = random.randint(1,5)
        price = product_data[pid-1][2]
        orders.append((cid, pid, qty, round(price*qty,2), random.choice(statuses),
                       (datetime.now()-timedelta(days=random.randint(1,180))).strftime("%Y-%m-%d")))
    cursor.executemany(
        "INSERT INTO orders (customer_id,product_id,quantity,order_total,status,order_date) VALUES (?,?,?,?,?,?)",
        orders
    )
    conn.commit()
    conn.close()
    print(f"[INFO] Default SQLite DB seeded at {DB_PATH}")


# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────

def is_mutation_query(sql: str) -> bool:
    sql_upper = sql.upper().strip()
    return any(
        sql_upper.startswith(kw) or f" {kw} " in sql_upper or f"\n{kw} " in sql_upper
        for kw in BLOCKED_KEYWORDS
    )


def _rows_from_cursor(cursor) -> dict:
    rows = cursor.fetchall()
    columns = [desc[0] for desc in cursor.description] if cursor.description else []
    return {"columns": columns, "rows": [list(r) for r in rows],
            "row_count": len(rows), "error": None}


# ─────────────────────────────────────────────
# DYNAMIC SCHEMA EXTRACTION
# ─────────────────────────────────────────────

def get_schema_info_dynamic(db_type: str, config: dict) -> dict:
    """Returns { item_name: { columns: [...], row_count: N } } for any DB type."""

    # ── SQLite ────────────────────────────────
    if db_type == "SQLite":
        conn = sqlite3.connect(config.get("path", DB_PATH))
        try:
            cur = conn.cursor()
            cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")
            tables = [r[0] for r in cur.fetchall()]
            schema = {}
            for t in tables:
                cur.execute(f"PRAGMA table_info({t})")
                cols = [{"name": r[1], "type": r[2]} for r in cur.fetchall()]
                cur.execute(f"SELECT COUNT(*) FROM {t}")
                schema[t] = {"columns": cols, "row_count": cur.fetchone()[0]}
            return schema
        finally:
            conn.close()

    # ── CockroachDB (PostgreSQL-compatible) ───
    elif db_type == "CockroachDB":
        if not psycopg2:
            raise ImportError("Install 'psycopg2-binary' for CockroachDB support.")
        conn = psycopg2.connect(config.get("dsn"), connect_timeout=5)
        try:
            cur = conn.cursor()
            cur.execute("""
                SELECT table_name FROM information_schema.tables
                WHERE table_schema = 'public' AND table_type = 'BASE TABLE'
            """)
            tables = [r[0] for r in cur.fetchall()]
            schema = {}
            for t in tables:
                cur.execute("""
                    SELECT column_name, data_type FROM information_schema.columns
                    WHERE table_schema='public' AND table_name=%s ORDER BY ordinal_position
                """, (t,))
                cols = [{"name": r[0], "type": r[1]} for r in cur.fetchall()]
                cur.execute(f'SELECT COUNT(*) FROM "{t}"')
                schema[t] = {"columns": cols, "row_count": cur.fetchone()[0]}
            return schema
        finally:
            conn.close()

    # ── MySQL ─────────────────────────────────
    elif db_type == "MySQL":
        if not pymysql:
            raise ImportError("Install 'pymysql' for MySQL support.")
        conn = pymysql.connect(host=config["host"], port=int(config.get("port",3306)),
                               user=config["user"], password=config.get("password",""),
                               database=config["database"], connect_timeout=5)
        try:
            cur = conn.cursor()
            cur.execute("SHOW TABLES")
            tables = [r[0] for r in cur.fetchall()]
            schema = {}
            for t in tables:
                cur.execute(f"DESCRIBE `{t}`")
                cols = [{"name": r[0], "type": r[1]} for r in cur.fetchall()]
                cur.execute(f"SELECT COUNT(*) FROM `{t}`")
                schema[t] = {"columns": cols, "row_count": cur.fetchone()[0]}
            return schema
        finally:
            conn.close()

    # ── PostgreSQL ────────────────────────────
    elif db_type == "PostgreSQL":
        if not psycopg2:
            raise ImportError("Install 'psycopg2-binary' for PostgreSQL support.")
        conn = psycopg2.connect(host=config["host"], port=int(config.get("port",5432)),
                                user=config["user"], password=config.get("password",""),
                                database=config["database"], connect_timeout=5)
        try:
            cur = conn.cursor()
            cur.execute("""SELECT table_name FROM information_schema.tables
                           WHERE table_schema='public' AND table_type='BASE TABLE'""")
            tables = [r[0] for r in cur.fetchall()]
            schema = {}
            for t in tables:
                cur.execute("""SELECT column_name, data_type FROM information_schema.columns
                               WHERE table_schema='public' AND table_name=%s
                               ORDER BY ordinal_position""", (t,))
                cols = [{"name": r[0], "type": r[1]} for r in cur.fetchall()]
                cur.execute(f'SELECT COUNT(*) FROM "{t}"')
                schema[t] = {"columns": cols, "row_count": cur.fetchone()[0]}
            return schema
        finally:
            conn.close()

    # ── MSSQL ─────────────────────────────────
    elif db_type == "MSSQL":
        if not pymssql:
            raise ImportError("Install 'pymssql' for MSSQL support.")
        conn = pymssql.connect(host=config["host"], port=int(config.get("port",1433)),
                               user=config["user"], password=config.get("password",""),
                               database=config["database"], timeout=5)
        try:
            cur = conn.cursor()
            cur.execute("SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_TYPE='BASE TABLE'")
            tables = [r[0] for r in cur.fetchall()]
            schema = {}
            for t in tables:
                cur.execute("SELECT COLUMN_NAME, DATA_TYPE FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME=%s", (t,))
                cols = [{"name": r[0], "type": r[1]} for r in cur.fetchall()]
                cur.execute(f"SELECT COUNT(*) FROM [{t}]")
                schema[t] = {"columns": cols, "row_count": cur.fetchone()[0]}
            return schema
        finally:
            conn.close()

    # ── Oracle ────────────────────────────────
    elif db_type == "Oracle":
        if not oracledb:
            raise ImportError("Install 'oracledb' for Oracle support.")
        conn = oracledb.connect(user=config["user"], password=config["password"],
                                host=config["host"], port=int(config.get("port",1521)),
                                service_name=config.get("service_name"))
        try:
            cur = conn.cursor()
            cur.execute("SELECT TABLE_NAME FROM USER_TABLES ORDER BY TABLE_NAME")
            tables = [r[0] for r in cur.fetchall()]
            schema = {}
            for t in tables:
                cur.execute("SELECT COLUMN_NAME, DATA_TYPE FROM USER_TAB_COLUMNS WHERE TABLE_NAME=:1 ORDER BY COLUMN_ID", [t])
                cols = [{"name": r[0], "type": r[1]} for r in cur.fetchall()]
                cur.execute(f'SELECT COUNT(*) FROM "{t}"')
                schema[t] = {"columns": cols, "row_count": cur.fetchone()[0]}
            return schema
        finally:
            conn.close()

    # ── MongoDB ───────────────────────────────
    elif db_type == "MongoDB":
        if not MongoClient:
            raise ImportError("Install 'pymongo' for MongoDB support.")
        client = MongoClient(config.get("uri","mongodb://localhost:27017"), serverSelectionTimeoutMS=5000)
        try:
            db = client[config["database"]]
            schema = {}
            for col_name in db.list_collection_names():
                if col_name.startswith("system."): continue
                col = db[col_name]
                sample = col.find_one()
                cols = [{"name": k, "type": type(v).__name__} for k,v in sample.items()] if sample else [{"name":"_id","type":"ObjectId"}]
                schema[col_name] = {"columns": cols, "row_count": col.count_documents({})}
            return schema
        finally:
            client.close()

    # ── Redis ─────────────────────────────────
    elif db_type == "Redis":
        if not redis:
            raise ImportError("Install 'redis' for Redis support.")
        r = redis.Redis(
            host=config.get("host","localhost"),
            port=int(config.get("port",6379)),
            password=config.get("password") or None,
            db=int(config.get("db",0)),
            decode_responses=True,
            socket_connect_timeout=5
        )
        r.ping()
        # Group keys by prefix (prefix:* → one "table")
        all_keys = r.keys("*")
        groups = {}
        for key in all_keys[:500]:   # cap at 500 keys
            prefix = key.split(":")[0] if ":" in key else "keys"
            groups.setdefault(prefix, []).append(key)

        schema = {}
        for prefix, keys in groups.items():
            sample_key = keys[0]
            key_type = r.type(sample_key)
            if key_type == "hash":
                fields = r.hkeys(sample_key)
                cols = [{"name": f, "type": "string"} for f in fields]
            elif key_type == "string":
                cols = [{"name": "value", "type": "string"}]
            elif key_type == "list":
                cols = [{"name": "item", "type": "string"}]
            elif key_type == "set":
                cols = [{"name": "member", "type": "string"}]
            elif key_type == "zset":
                cols = [{"name": "member", "type": "string"}, {"name": "score", "type": "float"}]
            else:
                cols = [{"name": "value", "type": key_type}]
            schema[prefix] = {"columns": cols, "row_count": len(keys)}
        return schema if schema else {"(empty)": {"columns": [{"name":"info","type":"string"}], "row_count": 0}}

    # ── DynamoDB ──────────────────────────────
    elif db_type == "DynamoDB":
        if not boto3:
            raise ImportError("Install 'boto3' for DynamoDB support.")
        session = boto3.Session(
            aws_access_key_id=config.get("access_key"),
            aws_secret_access_key=config.get("secret_key"),
            region_name=config.get("region","us-east-1")
        )
        dynamodb = session.resource("dynamodb")
        client_ddb = session.client("dynamodb")
        tables_list = client_ddb.list_tables()["TableNames"]
        schema = {}
        for table_name in tables_list:
            table = dynamodb.Table(table_name)
            table.load()
            attrs = table.attribute_definitions
            cols = [{"name": a["AttributeName"], "type": a["AttributeType"]} for a in attrs]
            schema[table_name] = {"columns": cols, "row_count": table.item_count}
        return schema

    # ── Cassandra ─────────────────────────────
    elif db_type == "Cassandra":
        if not Cluster:
            raise ImportError("Install 'cassandra-driver' for Cassandra support.")
        auth = PlainTextAuthProvider(config["username"], config["password"]) if config.get("username") else None
        cluster = Cluster(
            contact_points=config.get("hosts","localhost").split(","),
            port=int(config.get("port",9042)),
            auth_provider=auth
        )
        session_c = cluster.connect()
        keyspace = config["keyspace"]
        rows = session_c.execute(
            "SELECT table_name FROM system_schema.tables WHERE keyspace_name=%s", [keyspace]
        )
        schema = {}
        for row in rows:
            t = row.table_name
            cols_rows = session_c.execute(
                "SELECT column_name, type FROM system_schema.columns WHERE keyspace_name=%s AND table_name=%s",
                [keyspace, t]
            )
            cols = [{"name": r.column_name, "type": r.type} for r in cols_rows]
            count_row = session_c.execute(f'SELECT COUNT(*) FROM "{keyspace}"."{t}"').one()
            schema[t] = {"columns": cols, "row_count": count_row[0] if count_row else 0}
        cluster.shutdown()
        return schema

    # # ── Turso (libSQL / SQLite via URL) ───────
    # elif db_type == "Turso":
    #     if not libsql:
    #         raise ImportError("Install 'libsql-experimental' for Turso support.")
    #     conn = libsql.connect(
    #         database=config.get("url"),
    #         auth_token=config.get("auth_token")
    #     )
    #     cur = conn.cursor()
    #     cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")
    #     tables = [r[0] for r in cur.fetchall()]
    #     schema = {}
    #     for t in tables:
    #         cur.execute(f"PRAGMA table_info({t})")
    #         cols = [{"name": r[1], "type": r[2]} for r in cur.fetchall()]
    #         cur.execute(f"SELECT COUNT(*) FROM {t}")
    #         schema[t] = {"columns": cols, "row_count": cur.fetchone()[0]}
    #     return schema

    # ── Elasticsearch ─────────────────────────
    elif db_type == "Elasticsearch":
        if not Elasticsearch:
            raise ImportError("Install 'elasticsearch' for ES support.")
        auth = (config["username"], config["password"]) if config.get("username") else None
        es = Elasticsearch(config.get("host","http://localhost:9200"), basic_auth=auth, request_timeout=5)
        index = config.get("index")
        mapping = es.indices.get_mapping(index=index)
        props = mapping[index]["mappings"].get("properties",{})
        cols = [{"name": k, "type": v.get("type","object")} for k,v in props.items()]
        count = es.count(index=index).get("count",0)
        return {index: {"columns": cols, "row_count": count}}

    # ── Neo4j ─────────────────────────────────
    elif db_type == "Neo4j":
        if not GraphDatabase:
            raise ImportError("Install 'neo4j' for Neo4j support.")
        driver = GraphDatabase.driver(
            config.get("uri","bolt://localhost:7687"),
            auth=(config.get("username","neo4j"), config.get("password"))
        )
        try:
            schema = {}
            with driver.session(database=config.get("database","neo4j")) as s:
                for row in s.run("CALL db.labels()"):
                    label = row[0]
                    sample = s.run(f"MATCH (n:`{label}`) RETURN n LIMIT 1").single()
                    cols = [{"name": k, "type": "Property"} for k in sample[0].keys()] if sample else [{"name":"id","type":"Integer"}]
                    count = s.run(f"MATCH (n:`{label}`) RETURN count(n)").single()[0]
                    schema[label] = {"columns": cols, "row_count": count}
            return schema
        finally:
            driver.close()

    # ── BigQuery ──────────────────────────────
    elif db_type == "BigQuery":
        if not bigquery:
            raise ImportError("Install 'google-cloud-bigquery' for BigQuery support.")
        creds = service_account.Credentials.from_service_account_info(json.loads(config["credentials_json"]))
        client = bigquery.Client(credentials=creds, project=config["project_id"])
        dataset_ref = client.dataset(config["dataset"])
        schema = {}
        for t in client.list_tables(dataset_ref):
            table = client.get_table(dataset_ref.table(t.table_id))
            cols = [{"name": f.name, "type": f.field_type} for f in table.schema]
            schema[t.table_id] = {"columns": cols, "row_count": table.num_rows}
        return schema

    # ── Snowflake ─────────────────────────────
    elif db_type == "Snowflake":
        if not snowflake:
            raise ImportError("Install 'snowflake-connector-python' for Snowflake support.")
        conn = snowflake.connector.connect(
            user=config["user"], password=config["password"],
            account=config["account"], warehouse=config.get("warehouse"),
            database=config["database"], schema=config.get("schema","PUBLIC")
        )
        try:
            cur = conn.cursor()
            cur.execute("SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_SCHEMA=CURRENT_SCHEMA() AND TABLE_TYPE='BASE TABLE'")
            tables = [r[0] for r in cur.fetchall()]
            schema = {}
            for t in tables:
                cur.execute("SELECT COLUMN_NAME,DATA_TYPE FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME=%s AND TABLE_SCHEMA=CURRENT_SCHEMA()", (t,))
                cols = [{"name": r[0], "type": r[1]} for r in cur.fetchall()]
                cur.execute(f'SELECT COUNT(*) FROM "{t}"')
                schema[t] = {"columns": cols, "row_count": cur.fetchone()[0]}
            return schema
        finally:
            conn.close()

    # ── CSV / Excel ───────────────────────────
    elif db_type == "CSV/Excel":
        schema = {}
        for name, df in config.get("tables",{}).items():
            cols = [{"name": str(c), "type": str(df[c].dtype)} for c in df.columns]
            schema[name] = {"columns": cols, "row_count": len(df)}
        return schema

    else:
        raise ValueError(f"Unsupported database type: {db_type}")


# ─────────────────────────────────────────────
# DYNAMIC QUERY EXECUTION
# ─────────────────────────────────────────────

def execute_query_dynamic(query: str, db_type: str, config: dict) -> dict:
    q = query.strip()
    if not q:
        return {"columns":[],"rows":[],"row_count":0,"error":"Query is empty."}

    # ── SQL databases ─────────────────────────
    if db_type in ["SQLite","MySQL","PostgreSQL","MSSQL","Oracle","BigQuery","Snowflake","CockroachDB","Turso","CSV/Excel"]:
        if is_mutation_query(q):
            return {"columns":[],"rows":[],"row_count":0,
                    "error":"⛔ Mutation queries (INSERT, UPDATE, DELETE, DROP, etc.) are not permitted."}
        try:
            if db_type == "SQLite":
                conn = sqlite3.connect(config.get("path", DB_PATH))
                conn.row_factory = sqlite3.Row
                try:
                    cur = conn.cursor(); cur.execute(q)
                    rows = cur.fetchall()
                    cols = [d[0] for d in cur.description] if cur.description else []
                    return {"columns":cols,"rows":[list(r) for r in rows],"row_count":len(rows),"error":None}
                except sqlite3.OperationalError as e:
                    msg = str(e)
                    if "no such table" in msg:
                        return {"columns":[],"rows":[],"row_count":0,"error":f"❌ Table not found: {msg.split('no such table:')[-1].strip()}"}
                    if "no such column" in msg:
                        return {"columns":[],"rows":[],"row_count":0,"error":f"❌ Column not found: {msg.split('no such column:')[-1].strip()}"}
                    return {"columns":[],"rows":[],"row_count":0,"error":f"❌ SQLite error: {msg}"}
                finally:
                    conn.close()

            elif db_type in ["PostgreSQL", "CockroachDB"]:
                if not psycopg2:
                    return {"columns":[],"rows":[],"row_count":0,"error":"❌ psycopg2-binary not installed."}
                dsn = config.get("dsn") if db_type == "CockroachDB" else None
                conn = psycopg2.connect(dsn) if dsn else psycopg2.connect(
                    host=config["host"], port=int(config.get("port",5432)),
                    user=config["user"], password=config.get("password",""),
                    database=config["database"]
                )
                try:
                    cur = conn.cursor(); cur.execute(q)
                    cols = [d[0] for d in cur.description] if cur.description else []
                    rows = cur.fetchall() if cur.description else []
                    conn.commit()
                    return {"columns":cols,"rows":[list(r) for r in rows],"row_count":len(rows),"error":None}
                except Exception as e:
                    return {"columns":[],"rows":[],"row_count":0,"error":f"❌ {db_type} error: {e}"}
                finally:
                    conn.close()

            elif db_type == "MySQL":
                if not pymysql:
                    return {"columns":[],"rows":[],"row_count":0,"error":"❌ pymysql not installed."}
                conn = pymysql.connect(host=config["host"], port=int(config.get("port",3306)),
                                       user=config["user"], password=config.get("password",""),
                                       database=config["database"])
                try:
                    cur = conn.cursor(); cur.execute(q)
                    cols = [d[0] for d in cur.description] if cur.description else []
                    return {"columns":cols,"rows":[list(r) for r in cur.fetchall()],"row_count":cur.rowcount,"error":None}
                except Exception as e:
                    return {"columns":[],"rows":[],"row_count":0,"error":f"❌ MySQL error: {e}"}
                finally:
                    conn.close()

            elif db_type == "MSSQL":
                if not pymssql:
                    return {"columns":[],"rows":[],"row_count":0,"error":"❌ pymssql not installed."}
                conn = pymssql.connect(host=config["host"], port=int(config.get("port",1433)),
                                       user=config["user"], password=config.get("password",""),
                                       database=config["database"])
                try:
                    cur = conn.cursor(); cur.execute(q)
                    cols = [d[0] for d in cur.description] if cur.description else []
                    return {"columns":cols,"rows":[list(r) for r in cur.fetchall()],"row_count":len(cur.fetchall()),"error":None}
                except Exception as e:
                    return {"columns":[],"rows":[],"row_count":0,"error":f"❌ MSSQL error: {e}"}
                finally:
                    conn.close()

            elif db_type == "Oracle":
                if not oracledb:
                    return {"columns":[],"rows":[],"row_count":0,"error":"❌ oracledb not installed."}
                conn = oracledb.connect(user=config["user"], password=config["password"],
                                        host=config["host"], port=int(config.get("port",1521)),
                                        service_name=config.get("service_name"))
                try:
                    cur = conn.cursor(); cur.execute(q)
                    cols = [d[0] for d in cur.description] if cur.description else []
                    return {"columns":cols,"rows":[list(r) for r in cur.fetchall()],"row_count":cur.rowcount,"error":None}
                except Exception as e:
                    return {"columns":[],"rows":[],"row_count":0,"error":f"❌ Oracle error: {e}"}
                finally:
                    conn.close()

            # elif db_type == "Turso":
            #     if not libsql:
            #         return {"columns":[],"rows":[],"row_count":0,"error":"❌ libsql-experimental not installed."}
            #     conn = libsql.connect(database=config.get("url"), auth_token=config.get("auth_token"))
            #     cur = conn.cursor(); cur.execute(q)
            #     cols = [d[0] for d in cur.description] if cur.description else []
            #     rows = cur.fetchall()
            #     return {"columns":cols,"rows":[list(r) for r in rows],"row_count":len(rows),"error":None}

            elif db_type == "CSV/Excel":
                if not config.get("tables"):
                    return {"columns":[],"rows":[],"row_count":0,"error":"❌ No files uploaded."}
                conn = sqlite3.connect(":memory:")
                for name, df in config["tables"].items():
                    df.to_sql(name, conn, index=False, if_exists="replace")
                try:
                    cur = conn.cursor(); cur.execute(q)
                    cols = [d[0] for d in cur.description] if cur.description else []
                    rows = cur.fetchall()
                    return {"columns":cols,"rows":[list(r) for r in rows],"row_count":len(rows),"error":None}
                except Exception as e:
                    return {"columns":[],"rows":[],"row_count":0,"error":f"❌ SQL error: {e}"}
                finally:
                    conn.close()

            elif db_type == "BigQuery":
                if not bigquery:
                    return {"columns":[],"rows":[],"row_count":0,"error":"❌ google-cloud-bigquery not installed."}
                creds = service_account.Credentials.from_service_account_info(json.loads(config["credentials_json"]))
                client = bigquery.Client(credentials=creds, project=config["project_id"])
                try:
                    results = client.query(q).result()
                    cols = [f.name for f in results.schema]
                    rows = [list(r.values()) for r in results]
                    return {"columns":cols,"rows":rows,"row_count":len(rows),"error":None}
                except Exception as e:
                    return {"columns":[],"rows":[],"row_count":0,"error":f"❌ BigQuery error: {e}"}

            elif db_type == "Snowflake":
                if not snowflake:
                    return {"columns":[],"rows":[],"row_count":0,"error":"❌ snowflake-connector-python not installed."}
                conn = snowflake.connector.connect(
                    user=config["user"], password=config["password"],
                    account=config["account"], warehouse=config.get("warehouse"),
                    database=config["database"], schema=config.get("schema","PUBLIC")
                )
                try:
                    cur = conn.cursor(); cur.execute(q)
                    cols = [d[0] for d in cur.description] if cur.description else []
                    return {"columns":cols,"rows":[list(r) for r in cur.fetchall()],"row_count":cur.rowcount,"error":None}
                except Exception as e:
                    return {"columns":[],"rows":[],"row_count":0,"error":f"❌ Snowflake error: {e}"}
                finally:
                    conn.close()

        except Exception as e:
            return {"columns":[],"rows":[],"row_count":0,"error":f"❌ Connection error: {e}"}

    # ── MongoDB ───────────────────────────────
    elif db_type == "MongoDB":
        if not MongoClient:
            return {"columns":[],"rows":[],"row_count":0,"error":"❌ pymongo not installed."}
        try:
            query_json = json.loads(q)
        except Exception as e:
            return {"columns":[],"rows":[],"row_count":0,"error":f"❌ Invalid MongoDB JSON: {e}"}
        col_name = query_json.get("collection")
        if not col_name:
            return {"columns":[],"rows":[],"row_count":0,"error":"❌ 'collection' field required."}
        action = query_json.get("action","find")
        if action not in ["find","aggregate"]:
            return {"columns":[],"rows":[],"row_count":0,"error":"⛔ Only 'find' and 'aggregate' allowed."}
        client = MongoClient(config.get("uri","mongodb://localhost:27017"), serverSelectionTimeoutMS=5000)
        try:
            db = client[config["database"]]
            col = db[col_name]
            if action == "find":
                filt = query_json.get("filter",{})
                proj = query_json.get("projection",None)
                sort = query_json.get("sort",None)
                limit_val = query_json.get("limit",100)
                cur = col.find(filt, proj)
                if sort: cur = cur.sort(list(sort.items()) if isinstance(sort,dict) else sort)
                if limit_val: cur = cur.limit(limit_val)
                docs = list(cur)
            else:
                docs = list(col.aggregate(query_json.get("pipeline",[])))
            if not docs:
                return {"columns":[],"rows":[],"row_count":0,"error":None}
            for doc in docs:
                for k,v in doc.items():
                    if ObjectId and isinstance(v, ObjectId): doc[k] = str(v)
            df = pd.json_normalize(docs)
            return {"columns":list(df.columns),"rows":df.fillna("").values.tolist(),"row_count":len(df),"error":None}
        except Exception as e:
            return {"columns":[],"rows":[],"row_count":0,"error":f"❌ MongoDB error: {e}"}
        finally:
            client.close()

    # ── Redis ─────────────────────────────────
    elif db_type == "Redis":
        if not redis:
            return {"columns":[],"rows":[],"row_count":0,"error":"❌ redis not installed."}
        try:
            r = redis.Redis(host=config.get("host","localhost"), port=int(config.get("port",6379)),
                            password=config.get("password") or None, db=int(config.get("db",0)),
                            decode_responses=True)
            # Query format: "GET key", "HGETALL key", "KEYS pattern", "LRANGE key 0 -1"
            parts = q.split()
            cmd = parts[0].upper()
            args = parts[1:]
            if cmd in ["SET","DEL","EXPIRE","RENAME","FLUSHDB","FLUSHALL"]:
                return {"columns":[],"rows":[],"row_count":0,"error":"⛔ Write operations not permitted."}
            result = r.execute_command(cmd, *args)
            if isinstance(result, list):
                rows = [[item] for item in result]
                return {"columns":["value"],"rows":rows,"row_count":len(rows),"error":None}
            elif isinstance(result, dict):
                rows = [[k,v] for k,v in result.items()]
                return {"columns":["field","value"],"rows":rows,"row_count":len(rows),"error":None}
            else:
                return {"columns":["result"],"rows":[[str(result)]],"row_count":1,"error":None}
        except Exception as e:
            return {"columns":[],"rows":[],"row_count":0,"error":f"❌ Redis error: {e}"}

    # ── DynamoDB ──────────────────────────────
    elif db_type == "DynamoDB":
        if not boto3:
            return {"columns":[],"rows":[],"row_count":0,"error":"❌ boto3 not installed."}
        try:
            query_json = json.loads(q)
        except Exception as e:
            return {"columns":[],"rows":[],"row_count":0,"error":f"❌ Invalid DynamoDB JSON: {e}"}
        table_name = query_json.get("table")
        if not table_name:
            return {"columns":[],"rows":[],"row_count":0,"error":"❌ 'table' field required in DynamoDB query JSON."}
        action = query_json.get("action","scan")
        if action not in ["scan","query"]:
            return {"columns":[],"rows":[],"row_count":0,"error":"⛔ Only 'scan' and 'query' actions allowed."}
        try:
            session = boto3.Session(aws_access_key_id=config.get("access_key"),
                                    aws_secret_access_key=config.get("secret_key"),
                                    region_name=config.get("region","us-east-1"))
            table = session.resource("dynamodb").Table(table_name)
            kwargs = {}
            if "filter_expression" in query_json:
                kwargs["FilterExpression"] = query_json["filter_expression"]
            if "limit" in query_json:
                kwargs["Limit"] = query_json["limit"]
            if action == "scan":
                response = table.scan(**kwargs)
            else:
                kwargs["KeyConditionExpression"] = query_json.get("key_condition")
                response = table.query(**kwargs)
            items = response.get("Items",[])
            if not items:
                return {"columns":[],"rows":[],"row_count":0,"error":None}
            df = pd.json_normalize(items)
            return {"columns":list(df.columns),"rows":df.fillna("").values.tolist(),"row_count":len(df),"error":None}
        except Exception as e:
            return {"columns":[],"rows":[],"row_count":0,"error":f"❌ DynamoDB error: {e}"}

    # ── Cassandra ─────────────────────────────
    elif db_type == "Cassandra":
        if not Cluster:
            return {"columns":[],"rows":[],"row_count":0,"error":"❌ cassandra-driver not installed."}
        blocked_cql = ["INSERT","UPDATE","DELETE","DROP","ALTER","TRUNCATE","CREATE"]
        if any(q.upper().startswith(kw) for kw in blocked_cql):
            return {"columns":[],"rows":[],"row_count":0,"error":"⛔ Write CQL operations not permitted."}
        try:
            auth = PlainTextAuthProvider(config["username"],config["password"]) if config.get("username") else None
            cluster = Cluster(contact_points=config.get("hosts","localhost").split(","),
                              port=int(config.get("port",9042)), auth_provider=auth)
            session_c = cluster.connect(config.get("keyspace"))
            rows_result = session_c.execute(q)
            cols = list(rows_result.column_names) if rows_result.column_names else []
            rows = [list(r) for r in rows_result]
            cluster.shutdown()
            return {"columns":cols,"rows":rows,"row_count":len(rows),"error":None}
        except Exception as e:
            return {"columns":[],"rows":[],"row_count":0,"error":f"❌ Cassandra error: {e}"}

    # ── Elasticsearch ─────────────────────────
    elif db_type == "Elasticsearch":
        if not Elasticsearch:
            return {"columns":[],"rows":[],"row_count":0,"error":"❌ elasticsearch not installed."}
        try:
            query_json = json.loads(q)
        except Exception as e:
            return {"columns":[],"rows":[],"row_count":0,"error":f"❌ Invalid ES JSON: {e}"}
        auth = (config["username"],config["password"]) if config.get("username") else None
        es = Elasticsearch(config.get("host","http://localhost:9200"), basic_auth=auth, request_timeout=5)
        try:
            res = es.search(index=config.get("index"), body=query_json)
            hits = res["hits"]["hits"]
            if not hits:
                return {"columns":[],"rows":[],"row_count":0,"error":None}
            docs = [{**h.get("_source",{}), "_id":h.get("_id")} for h in hits]
            df = pd.json_normalize(docs)
            return {"columns":list(df.columns),"rows":df.fillna("").values.tolist(),"row_count":len(df),"error":None}
        except Exception as e:
            return {"columns":[],"rows":[],"row_count":0,"error":f"❌ Elasticsearch error: {e}"}

    # ── Neo4j ─────────────────────────────────
    elif db_type == "Neo4j":
        if not GraphDatabase:
            return {"columns":[],"rows":[],"row_count":0,"error":"❌ neo4j not installed."}
        blocked_cypher = ["CREATE","MERGE","DELETE","DETACH","SET","REMOVE"]
        if any(f" {kw} " in q.upper() or q.upper().startswith(kw) for kw in blocked_cypher):
            return {"columns":[],"rows":[],"row_count":0,"error":"⛔ Write Cypher operations not permitted."}
        driver = GraphDatabase.driver(config.get("uri","bolt://localhost:7687"),
                                      auth=(config.get("username","neo4j"),config.get("password")))
        try:
            with driver.session(database=config.get("database","neo4j")) as s:
                records = []
                for record in s.run(q):
                    row_dict = {}
                    for key in record.keys():
                        val = record[key]
                        if hasattr(val,"items"):
                            for pk,pv in val.items(): row_dict[f"{key}_{pk}"] = str(pv)
                        else:
                            row_dict[key] = str(val)
                    records.append(row_dict)
                if not records:
                    return {"columns":[],"rows":[],"row_count":0,"error":None}
                df = pd.json_normalize(records)
                return {"columns":list(df.columns),"rows":df.fillna("").values.tolist(),"row_count":len(df),"error":None}
        except Exception as e:
            return {"columns":[],"rows":[],"row_count":0,"error":f"❌ Neo4j error: {e}"}
        finally:
            driver.close()

    else:
        return {"columns":[],"rows":[],"row_count":0,"error":f"❌ Unsupported database type: {db_type}"}


# ─────────────────────────────────────────────
# BACKWARD COMPATIBILITY
# ─────────────────────────────────────────────

def execute_query(sql: str) -> dict:
    return execute_query_dynamic(sql, "SQLite", {"path": DB_PATH})

def get_schema_info() -> dict:
    return get_schema_info_dynamic("SQLite", {"path": DB_PATH})


# Seed default DB on import
create_and_seed_db()
