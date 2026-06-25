"""
main.py
-------
Streamlit UI for the Natural Language to SQL Engine.

Features:
- Natural language input
- SQL generation and display (editable)
- Query execution against SQLite
- Results table with row count
- Query history (session state)
- Schema explorer sidebar
- CSV export
- Edge case handling
"""

import streamlit as st
import pandas as pd
import io
from llm import generate_sql
from database import execute_query, get_schema_info

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────

st.set_page_config(
    page_title="NL → SQL Engine",
    page_icon="🗄️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# CUSTOM CSS
# ─────────────────────────────────────────────

st.markdown("""
<style>
    .main-title {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1a1a2e;
        margin-bottom: 0.2rem;
    }
    .subtitle {
        font-size: 1rem;
        color: #666;
        margin-bottom: 2rem;
    }
    .sql-box {
        background-color: #1e1e2e;
        color: #cdd6f4;
        padding: 1rem;
        border-radius: 8px;
        font-family: 'Courier New', monospace;
        font-size: 0.9rem;
        white-space: pre-wrap;
        border-left: 4px solid #89b4fa;
    }
    .result-meta {
        font-size: 0.85rem;
        color: #888;
        margin-bottom: 0.5rem;
    }
    .history-item {
        padding: 0.5rem;
        border-radius: 6px;
        cursor: pointer;
        margin-bottom: 0.3rem;
        border: 1px solid #e0e0e0;
        font-size: 0.85rem;
    }
    .error-box {
        background-color: #fff0f0;
        border-left: 4px solid #ff4b4b;
        padding: 0.8rem 1rem;
        border-radius: 6px;
        color: #cc0000;
    }
    .success-box {
        background-color: #f0fff4;
        border-left: 4px solid #00cc66;
        padding: 0.8rem 1rem;
        border-radius: 6px;
        color: #006633;
    }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# SESSION STATE INIT
# ─────────────────────────────────────────────

if "history" not in st.session_state:
    st.session_state.history = []       # list of {nl, sql, result}

if "current_nl" not in st.session_state:
    st.session_state.current_nl = ""

if "current_sql" not in st.session_state:
    st.session_state.current_sql = ""

if "current_result" not in st.session_state:
    st.session_state.current_result = None


# ─────────────────────────────────────────────
# SIDEBAR — SCHEMA EXPLORER + HISTORY
# ─────────────────────────────────────────────

with st.sidebar:
    st.markdown("### 🗂️ Schema Explorer")
    schema_info = get_schema_info()

    for table_name, info in schema_info.items():
        with st.expander(f"📋 {table_name} ({info['row_count']} rows)"):
            for col in info["columns"]:
                st.markdown(f"- `{col['name']}` — *{col['type']}*")

    st.divider()

    st.markdown("### 🕘 Query History")
    if not st.session_state.history:
        st.caption("No queries yet. Run one above!")
    else:
        for i, item in enumerate(reversed(st.session_state.history)):
            label = item["nl"][:45] + "..." if len(item["nl"]) > 45 else item["nl"]
            if st.button(f"🔁 {label}", key=f"history_{i}", use_container_width=True):
                st.session_state.current_nl = item["nl"]
                st.session_state.current_sql = item["sql"]
                st.session_state.current_result = item["result"]
                st.rerun()

    if st.session_state.history:
        if st.button("🗑️ Clear History", use_container_width=True):
            st.session_state.history = []
            st.rerun()


# ─────────────────────────────────────────────
# MAIN UI
# ─────────────────────────────────────────────

st.markdown('<div class="main-title">🗄️ Natural Language → SQL Engine</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Describe what data you want in plain English. Get SQL. See results instantly.</div>', unsafe_allow_html=True)

# Example queries
st.markdown("**💡 Try these:**")
examples = [
    "List all customers",
    "Show top 5 customers by total spend",
    "How many products are out of stock?",
    "Show all orders placed in the last 30 days",
    "Which product category has the highest average price?",
]
cols = st.columns(len(examples))
for i, example in enumerate(examples):
    if cols[i].button(example, key=f"ex_{i}", use_container_width=True):
        st.session_state.current_nl = example
        st.session_state.current_sql = ""
        st.session_state.current_result = None
        st.rerun()

st.divider()

# ─── Input ───────────────────────────────────
nl_input = st.text_area(
    "📝 Describe what data you want",
    value=st.session_state.current_nl,
    placeholder="e.g. Show me all orders placed in the last 30 days",
    height=90,
    key="nl_input_area",
)

col1, col2 = st.columns([1, 5])
generate_btn = col1.button("⚡ Generate SQL", type="primary", use_container_width=True)
clear_btn = col2.button("✖ Clear", use_container_width=False)

if clear_btn:
    st.session_state.current_nl = ""
    st.session_state.current_sql = ""
    st.session_state.current_result = None
    st.rerun()

# ─── Step 1: Generate SQL ────────────────────
if generate_btn:
    if not nl_input or len(nl_input.strip()) < 5:
        st.warning("⚠️ Please describe what data you need. Your input is too short.")
    else:
        with st.spinner("🤖 Generating SQL..."):
            result = generate_sql(nl_input)

        if result["error"]:
            st.markdown(f'<div class="error-box">{result["error"]}</div>', unsafe_allow_html=True)
        else:
            st.session_state.current_nl = nl_input
            st.session_state.current_sql = result["sql"]
            st.session_state.current_result = None  # reset results on new generation
            st.rerun()

# ─── Step 2: Show Generated SQL ─────────────
if st.session_state.current_sql:
    st.markdown("#### 🔍 Generated SQL")
    st.caption("You can edit the query below before running it.")

    edited_sql = st.text_area(
        label="SQL Query (editable)",
        value=st.session_state.current_sql,
        height=120,
        key="sql_editor",
        label_visibility="collapsed",
    )

    run_btn = st.button("▶️ Run Query", type="primary")

    # ─── Step 3: Execute Query ───────────────
    if run_btn:
        if not edited_sql.strip():
            st.warning("SQL query is empty.")
        else:
            with st.spinner("⚙️ Executing query..."):
                query_result = execute_query(edited_sql.strip())

            st.session_state.current_result = query_result

            # Save to history
            st.session_state.history.append({
                "nl": st.session_state.current_nl,
                "sql": edited_sql.strip(),
                "result": query_result,
            })
            st.rerun()

# ─── Step 4: Show Results ───────────────────
if st.session_state.current_result:
    result = st.session_state.current_result
    st.divider()
    st.markdown("#### 📊 Results")

    if result["error"]:
        st.markdown(f'<div class="error-box">{result["error"]}</div>', unsafe_allow_html=True)

    elif result["row_count"] == 0:
        st.markdown('<div class="success-box">✅ Query ran successfully but returned no results.</div>', unsafe_allow_html=True)

    else:
        st.markdown(f'<div class="result-meta">Showing {result["row_count"]} row(s)</div>', unsafe_allow_html=True)

        df = pd.DataFrame(result["rows"], columns=result["columns"])

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
            height=min(400, 50 + len(df) * 35),
        )

        # CSV Export
        csv_buffer = io.StringIO()
        df.to_csv(csv_buffer, index=False)
        st.download_button(
            label="⬇️ Download as CSV",
            data=csv_buffer.getvalue(),
            file_name="query_results.csv",
            mime="text/csv",
        )
