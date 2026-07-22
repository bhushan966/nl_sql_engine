"""
main.py
-------
Streamlit UI — Natural Language to Multi-DB Query Engine
Supports 16 database types.
"""

import streamlit as st
import pandas as pd
import io
import os
import json
from llm import generate_query
from database import execute_query_dynamic, get_schema_info_dynamic

st.set_page_config(
    page_title="QueryMind — NL to DB",
    page_icon="🗄️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    .main-title { font-size:2.8rem; font-weight:700; color:white; margin-bottom:0.3rem; text-align:center; }
    .subtitle   { font-size:1.1rem; color:#aaa; margin-bottom:2rem; text-align:center; }
    .result-meta{ font-size:0.85rem; color:#888; margin-bottom:0.5rem; }
    .error-box  { background:#fff0f0; border-left:4px solid #ff4b4b; padding:0.8rem 1rem; border-radius:6px; color:#cc0000; }
    .success-box{ background:#f0fff4; border-left:4px solid #00cc66; padding:0.8rem 1rem; border-radius:6px; color:#006633; }
</style>
""", unsafe_allow_html=True)

# ── Session state ─────────────────────────────────────────────────────────────
for k, v in {
    "db_type": "SQLite",
    "db_config": {"path": "ecommerce.db"},
    "db_connected": True,
    "schema_info": {},
    "history": [],
    "current_nl": "",
    "current_sql": "",
    "current_result": None,
    "csv_tables": {},
    "_query_count": 0,
    "just_connected": False,
    "query_count": 0,
    "query_limit": 5,
}.items():
    if k not in st.session_state:
        st.session_state[k] = v

if not st.session_state.schema_info:
    try:
        st.session_state.schema_info = get_schema_info_dynamic("SQLite", {"path": "ecommerce.db"})
    except Exception:
        pass

ALL_DB_TYPES = [
    "SQLite (Default/Local)", "SQLite (Upload File)", "CSV / Excel Upload",
    "CockroachDB",
    "MySQL", "PostgreSQL", "MSSQL", "Oracle",
    "MongoDB", "Redis", "DynamoDB", "Cassandra",
    "Elasticsearch", "Neo4j",
    "BigQuery", "Snowflake",
]

def current_index():
    t = st.session_state.db_type
    path = st.session_state.db_config.get("path", "")
    if t == "SQLite" and path == "ecommerce.db": return 0
    if t == "SQLite" and path != "ecommerce.db": return 1
    mapping = {
        "CSV/Excel": 2, "CockroachDB": 3, "MySQL": 4, "PostgreSQL": 5,
        "MSSQL": 6, "Oracle": 7, "MongoDB": 8, "Redis": 9,
        "DynamoDB": 10, "Cassandra": 11, "Elasticsearch": 12,
        "Neo4j": 13, "BigQuery": 14, "Snowflake": 15,
    }
    return mapping.get(t, 0)

# ─────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🔌 Database Connection")
    db_sel = st.selectbox("Select Database Type", ALL_DB_TYPES, index=current_index())

    config = {}
    mapped = "SQLite"

    if db_sel == "SQLite (Default/Local)":
        mapped = "SQLite"
        config = {"path": "ecommerce.db"}
        st.caption("✨ Demo database — try it instantly, no setup needed.")

    elif db_sel == "SQLite (Upload File)":
        mapped = "SQLite"
        f = st.file_uploader("Upload .db or .sqlite file", type=["db", "sqlite"])
        if f:
            p = os.path.join(os.getcwd(), "uploaded_temp.db")
            with open(p, "wb") as fp: fp.write(f.getbuffer())
            config = {"path": p}
            st.success("Uploaded!")
        else:
            # File was removed — clear everything
            if st.session_state.db_config.get("path") == os.path.join(os.getcwd(), "uploaded_temp.db"):
                st.session_state.schema_info = {}
                st.session_state.db_connected = False
                st.session_state.current_nl = ""
                st.session_state.current_sql = ""
                st.session_state.current_result = None
                st.session_state.history = []
            config = {"path": st.session_state.db_config.get("path", "ecommerce.db")}

    elif db_sel == "CSV / Excel Upload":
        mapped = "CSV/Excel"
        files = st.file_uploader("Upload CSV / Excel files", type=["csv", "xlsx", "xls"], accept_multiple_files=True)
        if files:
            tables = {}
            for f in files:
                name = os.path.splitext(f.name)[0].replace(" ", "_").lower()
                try:
                    tables[name] = pd.read_csv(f) if f.name.endswith(".csv") else pd.read_excel(f)
                    st.success(f"✅ {name} ({len(tables[name])} rows)")
                except Exception as e:
                    st.error(f"❌ {f.name}: {e}")
            st.session_state.csv_tables = tables
        else:
            # File was removed — clear everything
            if st.session_state.db_type == "CSV/Excel":
                st.session_state.csv_tables = {}
                st.session_state.schema_info = {}
                st.session_state.db_connected = False
                st.session_state.current_nl = ""
                st.session_state.current_sql = ""
                st.session_state.current_result = None
        config = {"tables": st.session_state.csv_tables}

    elif db_sel == "CockroachDB":
        mapped = "CockroachDB"
        dsn = st.text_input("Connection DSN", placeholder="postgresql://user:pass@host:26257/db?sslmode=verify-full")
        config = {"dsn": dsn}

    elif db_sel == "MySQL":
        mapped = "MySQL"
        h = st.text_input("Host", value="localhost")
        p = st.number_input("Port", value=3306)
        u = st.text_input("User", value="root")
        pw = st.text_input("Password", type="password")
        db = st.text_input("Database Name")
        config = {"host": h, "port": p, "user": u, "password": pw, "database": db}

    elif db_sel == "PostgreSQL":
        mapped = "PostgreSQL"
        h = st.text_input("Host", value="localhost")
        p = st.number_input("Port", value=5432)
        u = st.text_input("User", value="postgres")
        pw = st.text_input("Password", type="password")
        db = st.text_input("Database Name")
        config = {"host": h, "port": p, "user": u, "password": pw, "database": db}

    elif db_sel == "MSSQL":
        mapped = "MSSQL"
        h = st.text_input("Host", value="localhost")
        p = st.number_input("Port", value=1433)
        u = st.text_input("User")
        pw = st.text_input("Password", type="password")
        db = st.text_input("Database Name")
        config = {"host": h, "port": p, "user": u, "password": pw, "database": db}

    elif db_sel == "Oracle":
        mapped = "Oracle"
        h = st.text_input("Host", value="localhost")
        p = st.number_input("Port", value=1521)
        u = st.text_input("User")
        pw = st.text_input("Password", type="password")
        sn = st.text_input("Service Name")
        config = {"host": h, "port": p, "user": u, "password": pw, "service_name": sn}

    elif db_sel == "MongoDB":
        mapped = "MongoDB"
        uri = st.text_input("URI", value="mongodb://localhost:27017")
        db = st.text_input("Database Name")
        config = {"uri": uri, "database": db}

    elif db_sel == "Redis":
        mapped = "Redis"
        h = st.text_input("Host", value="localhost")
        p = st.number_input("Port", value=6379)
        pw = st.text_input("Password (optional)", type="password")
        db_idx = st.number_input("DB Index", value=0)
        config = {"host": h, "port": p, "password": pw, "db": db_idx}
        st.caption("💡 Query format: `KEYS *` · `HGETALL user:1` · `LRANGE list:1 0 -1`")

    elif db_sel == "DynamoDB":
        mapped = "DynamoDB"
        ak = st.text_input("AWS Access Key")
        sk = st.text_input("AWS Secret Key", type="password")
        region = st.text_input("Region", value="us-east-1")
        config = {"access_key": ak, "secret_key": sk, "region": region}
        st.caption("💡 Query format: JSON with 'table' and 'action' (scan/query)")

    elif db_sel == "Cassandra":
        mapped = "Cassandra"
        hosts = st.text_input("Hosts (comma-separated)", value="localhost")
        p = st.number_input("Port", value=9042)
        ks = st.text_input("Keyspace")
        u = st.text_input("Username (optional)")
        pw = st.text_input("Password (optional)", type="password")
        config = {"hosts": hosts, "port": p, "keyspace": ks, "username": u, "password": pw}

    elif db_sel == "Elasticsearch":
        mapped = "Elasticsearch"
        h = st.text_input("Host", value="http://localhost:9200")
        idx = st.text_input("Index Name")
        u = st.text_input("Username (optional)")
        pw = st.text_input("Password (optional)", type="password")
        config = {"host": h, "index": idx, "username": u, "password": pw}

    elif db_sel == "Neo4j":
        mapped = "Neo4j"
        uri = st.text_input("Bolt URI", value="bolt://localhost:7687")
        u = st.text_input("Username", value="neo4j")
        pw = st.text_input("Password", type="password")
        db = st.text_input("Database", value="neo4j")
        config = {"uri": uri, "username": u, "password": pw, "database": db}

    elif db_sel == "BigQuery":
        mapped = "BigQuery"
        pid = st.text_input("Project ID")
        ds = st.text_input("Dataset")
        creds = st.text_area("Service Account JSON", height=100)
        config = {"project_id": pid, "dataset": ds, "credentials_json": creds}

    elif db_sel == "Snowflake":
        mapped = "Snowflake"
        acc = st.text_input("Account")
        u = st.text_input("User")
        pw = st.text_input("Password", type="password")
        wh = st.text_input("Warehouse")
        db = st.text_input("Database")
        sch = st.text_input("Schema", value="PUBLIC")
        config = {"account": acc, "user": u, "password": pw, "warehouse": wh, "database": db, "schema": sch}

    # ── Connect Button ────────────────────────
    if st.button("🔌 Connect", width="stretch", type="primary"):
        needs_db  = mapped in ["MySQL", "PostgreSQL", "MSSQL", "MongoDB", "BigQuery", "Snowflake", "Cassandra"]
        needs_idx = mapped == "Elasticsearch"
        needs_dsn = mapped == "CockroachDB"

        if needs_db and not config.get("database", "").strip():
            st.error("⚠️ Database name is required.")
        elif needs_idx and not config.get("index", "").strip():
            st.error("⚠️ Index name is required.")
        elif needs_dsn and not config.get("dsn", "").strip():
            st.error("⚠️ DSN is required.")
        elif mapped == "CSV/Excel" and not config.get("tables"):
            st.error("⚠️ Upload at least one file first.")
        else:
            with st.spinner("Connecting..."):
                try:
                    schema = get_schema_info_dynamic(mapped, config)
                    st.session_state.db_type = mapped
                    st.session_state.db_config = config
                    st.session_state.schema_info = schema
                    st.session_state.db_connected = True
                    st.session_state.history = []
                    st.session_state.current_nl = ""
                    st.session_state.current_sql = ""
                    st.session_state.current_result = None
                    st.session_state._query_count = 0
                    st.session_state.just_connected = True
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ {e}")

    if st.session_state.db_connected:
        label = (st.session_state.db_config.get("database")
                 or st.session_state.db_config.get("path")
                 or st.session_state.db_config.get("index")
                 or st.session_state.db_config.get("url", ""))
        st.success(f"🟢 **{st.session_state.db_type}** — {label}")
    
    if st.session_state.just_connected:
        st.success("🎉 Database connected successfully!")
        st.session_state.just_connected = False

    #disconnect button
    if st.session_state.db_connected:
        if st.button("🔌 Disconnect", width="stretch"):
            st.session_state.db_connected = False
            st.session_state.schema_info = {}
            st.session_state.current_nl = ""
            st.session_state.current_sql = ""
            st.session_state.current_result = None
            st.session_state.history = []
            st.session_state.csv_tables = {}
            st.session_state._query_count = 0
            st.rerun()

    st.divider()

    # ── Schema Explorer ───────────────────────
    st.markdown("### 🗂️ Schema Explorer")
    if not st.session_state.schema_info:
        st.caption("Connect a database to see its schema.")
    else:
        is_mongo = st.session_state.db_type == "MongoDB"
        icon = "🍃" if is_mongo else "📋"
        rows_label = "documents" if is_mongo else "rows"
        for name, info in st.session_state.schema_info.items():
            with st.expander(f"{icon} {name} ({info['row_count']} {rows_label})"):
                for col in info["columns"]:
                    st.markdown(f"- `{col['name']}` — *{col['type']}*")

    st.divider()

    # ── Query History ─────────────────────────
    st.markdown("### 🕘 Query History")
    if not st.session_state.history:
        st.caption("No queries yet.")
    else:
        for i, item in enumerate(reversed(st.session_state.history)):
            label = item["nl"][:45] + "..." if len(item["nl"]) > 45 else item["nl"]
            if st.button(f"🔁 {label}", key=f"h_{i}", width="stretch"):
                st.session_state.current_nl = item["nl"]
                st.session_state.current_sql = item["sql"]
                st.session_state.current_result = item["result"]
                st.rerun()
        if st.button("🗑️ Clear History", width="stretch"):
            st.session_state.history = []
            st.rerun()


# ─────────────────────────────────────────────
# MAIN UI
# ─────────────────────────────────────────────
st.markdown('<div class="main-title">QueryMind</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Natural Language → DB Engine · Connect any database · Ask in plain English · Get results instantly</div>', unsafe_allow_html=True)

if st.session_state.db_type == "SQLite" and st.session_state.db_config.get("path") == "ecommerce.db":
    st.info("🎯 You're using the demo database. Connect your own DB from the sidebar anytime.")
    st.markdown("**💡 Try these:**")
    examples = [
        "List all customers",
        "Top 5 customers by total spend",
        "Products out of stock",
        "Orders in last 30 days",
        "Highest avg price by category",
    ]
    cols = st.columns(len(examples))
    for i, ex in enumerate(examples):
        if cols[i].button(ex, key=f"ex_{i}", width="stretch"):
            st.session_state.current_nl = ex
            st.session_state.current_sql = ""
            st.session_state.current_result = None
            st.session_state._query_count += 1
            st.rerun()

st.divider()

hints = {
    "Redis":         "e.g.  Get all keys  |  Get user:1 details",
    "DynamoDB":      "e.g.  Scan all items from orders table",
    "Cassandra":     "e.g.  Select all rows from users",
    "MongoDB":       "e.g.  Find all products with price above 1000",
    "Neo4j":         "e.g.  Find all customers",
    "Elasticsearch": "e.g.  Search products in Electronics category",
}
placeholder = hints.get(st.session_state.db_type, "e.g.  Show all orders placed in the last 30 days")

# Dynamic key forces text area to reset after each query generation
# Show last query so user can reference it
if st.session_state.current_nl:
    st.caption(f"🔍 Last query: *{st.session_state.current_nl}*")

with st.form(key="query_form", clear_on_submit=False):
    nl_input = st.text_area(
        "📝 Describe what data you want",
        placeholder=placeholder,
        height=90,
        key="nl_area",
    )
    gen_btn = st.form_submit_button("⚡ Generate Query", type="primary")

remaining = st.session_state.query_limit - st.session_state.query_count
if remaining > 0:
    st.caption(f"🔢 {remaining} free queries remaining")
else:
    st.caption("🔢 0 free queries remaining")

if gen_btn:
    if st.session_state.query_count >= st.session_state.query_limit:
        st.warning("⚠️ You've used all 5 free queries. Contact **bhushankhaire05@gmail.com** to get full access.")
    elif not nl_input or len(nl_input.strip()) < 5:
        st.warning("⚠️ Please describe what data you need.")
    elif not st.session_state.schema_info:
        st.warning("⚠️ Connect a database first.")
    else:
        with st.spinner("🤖 Generating query..."):
            res = generate_query(nl_input, st.session_state.db_type, st.session_state.schema_info)
        if res["error"]:
            st.markdown(f'<div class="error-box">{res["error"]}</div>', unsafe_allow_html=True)
        else:
            st.session_state.current_nl = nl_input
            st.session_state.current_sql = res["query"]
            st.session_state.current_result = None
            st.session_state.query_count += 1  # ← increment counter
            st.rerun()

# ── Generated query (editable) ────────────────
if st.session_state.current_sql:
    labels = {
        "MongoDB": "MongoDB Query (JSON)", "Elasticsearch": "ES DSL (JSON)",
        "Neo4j": "Cypher Query", "Redis": "Redis Command",
        "DynamoDB": "DynamoDB JSON", "Cassandra": "CQL Query",
    }
    qlabel = labels.get(st.session_state.db_type, "SQL Query")
    st.markdown(f"#### 🔍 Generated {qlabel}")
    st.caption("Edit before running if needed.")

    edited = st.text_area(
        qlabel,
        value=st.session_state.current_sql,
        height=140,
        key=f"editor_{st.session_state._query_count}",
        label_visibility="collapsed",
    )

    if st.button("▶️ Run Query", type="primary"):
        if not edited.strip():
            st.warning("Query is empty.")
        else:
            with st.spinner("⚙️ Executing..."):
                result = execute_query_dynamic(
                    edited.strip(),
                    st.session_state.db_type,
                    st.session_state.db_config
                )
            st.session_state.current_result = result
            st.session_state.history.append({
                "nl": st.session_state.current_nl,
                "sql": edited.strip(),
                "result": result,
            })
            st.rerun()

# ── Results ───────────────────────────────────
if st.session_state.current_result:
    res = st.session_state.current_result
    st.divider()
    st.markdown("#### 📊 Results")

    if res["error"]:
        st.markdown(f'<div class="error-box">{res["error"]}</div>', unsafe_allow_html=True)
    elif res["row_count"] == 0:
        st.markdown('<div class="success-box">✅ Query ran successfully — no results returned.</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="result-meta">Showing {res["row_count"]} record(s)</div>', unsafe_allow_html=True)
        df = pd.DataFrame(res["rows"], columns=res["columns"])
        st.dataframe(df, width='stretch', hide_index=True, height=min(400, 50 + len(df) * 35))
        buf = io.StringIO()
        df.to_csv(buf, index=False)
        st.download_button("⬇️ Download CSV", buf.getvalue(), "results.csv", "text/csv")