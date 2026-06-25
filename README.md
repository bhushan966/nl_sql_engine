# 🗄️ Natural Language → SQL Engine

A Streamlit app that converts plain English questions into SQL queries, executes them against a real SQLite database, and displays results — all in one interface.

---

## 🚀 Run Locally

### 1. Clone and setup
```bash
git clone <your-repo-url>
cd nl_sql_engine
```

### 2. Create virtual environment
```bash
python -m venv .venv
source .venv/bin/activate        # Mac/Linux
.venv\Scripts\activate           # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Add your API key
Create a `.env` file:
```
GROQ_API_KEY=your_groq_api_key_here
```

### 5. Run the app
```bash
streamlit run main.py
```

The database is created and seeded automatically on first run. Open http://localhost:8501

---

## 🛠️ Technologies Used

| Tool | Why |
|------|-----|
| **Streamlit** | Fastest way to build interactive data apps in Python — no frontend code needed |
| **SQLite** | Zero-setup file-based database, perfect for local development |
| **Groq API (LLaMA 3 70B)** | Ultra-fast LLM inference for NL→SQL generation |
| **Pandas** | Clean tabular display and CSV export |
| **python-dotenv** | Secure API key management |

---

## 🗃️ Database Schema

**E-commerce schema with 3 tables and 260+ rows total:**

```sql
customers (customer_id, name, email, city, country, created_at)
products  (product_id, name, category, price, stock_quantity, created_at)
orders    (order_id, customer_id, product_id, quantity, order_total, status, order_date)
```

**Why this schema:**
- Realistic relationships (orders link customers to products)
- Supports both simple lookups and complex analytical queries (JOINs, GROUP BY, aggregations)
- Covers common real-world query patterns

---

## ✅ Features

- **NL → SQL**: Plain English → SQL via LLaMA 3 70B on Groq
- **Editable SQL**: Modify generated query before running
- **Results table**: Paginated, with row count indicator
- **Query history**: Click any past query to reload it
- **Schema explorer**: Sidebar showing all tables, columns, and row counts
- **CSV export**: Download any result set
- **Edge case handling**:
  - Mutation queries blocked (INSERT, UPDATE, DELETE, DROP)
  - Empty input blocked with helpful message
  - Missing table/column errors shown in plain English
  - Zero-row results handled gracefully

---

## ⚡ Query Speed & Caching (Bonus)

To improve speed for repeated or similar queries, I would introduce **semantic query caching**:

1. **Exact match cache**: Hash the natural language input → store (sql, result) in Redis or a local dict. If the same question is asked again, return instantly without hitting Groq or SQLite.

2. **Semantic cache**: Embed the NL query using a sentence transformer. For new queries, check cosine similarity against cached queries. If similarity > 0.92, return the cached SQL — avoiding a Groq API call entirely.

3. **Result TTL**: Cache results with a time-to-live (e.g. 5 minutes) so frequently-run queries don't hit SQLite every time, but data doesn't go stale.

**Trade-offs**: Caching adds memory overhead and complexity. Semantic caching can return slightly wrong SQL for queries that look similar but differ in intent. TTL-based caching may serve stale results if the underlying data changes frequently. For a read-heavy analytics tool like this one, the speed gains far outweigh these trade-offs.

---

## 📁 Project Structure

```
nl_sql_engine/
├── main.py          # Streamlit UI
├── database.py      # SQLite setup, seeding, query execution
├── llm.py           # Groq NL→SQL generation
├── requirements.txt
├── .env             # GROQ_API_KEY (not committed)
└── README.md
```

---

## 💡 Assumptions & Trade-offs

- Used SQLite over PostgreSQL for zero-setup local development
- LLaMA 3 70B chosen over 8B for better SQL accuracy on complex queries
- Temperature set to 0.1 for deterministic SQL generation
- Queries are limited to 100 rows by default to prevent UI overload
- Only SELECT queries are permitted — mutations are blocked at both LLM prompt and execution level
