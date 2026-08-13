# 🗄️ QueryMind — Natural Language to Database Engine

> Ask your database anything in plain English. QueryMind generates the query, executes it, and returns results instantly — no SQL knowledge needed to get started, and for power users, every generated query is fully editable before execution.

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-1.x-red)
![Groq](https://img.shields.io/badge/LLM-Groq%20API-orange)
![Databases](https://img.shields.io/badge/Databases-15+-green)
![License](https://img.shields.io/badge/License-Proprietary-red)

---

## 🚀 Live Demo
👉 [querymindnl2db.streamlit.app](https://querymindnl2db.streamlit.app)

> ✨ Try the demo instantly — no sign up, no setup. A pre-seeded e-commerce database loads automatically.

---

## ✨ What It Does

1. **Connect** any database from the sidebar
2. **Describe** what data you want in plain English
3. **See** the generated SQL / NoSQL / Cypher query
4. **Edit** the query if needed before running
5. **Execute** and view results instantly
6. **Download** results as CSV

---

## 🗃️ Supported Databases (15+)

| Category | Databases |
|---|---|
| SQL | SQLite, MySQL, PostgreSQL, MSSQL, Oracle, CockroachDB |
| Cloud Data Warehouses | BigQuery, Snowflake |
| NoSQL | MongoDB, Redis, DynamoDB, Cassandra |
| Search & Graph | Elasticsearch, Neo4j |
| File Upload | CSV, Excel |

### ☁️ Cloud PostgreSQL Support
QueryMind works with any cloud-hosted PostgreSQL including:
- **Neon** — neon.tech
- **Supabase** — supabase.com
- **Railway** — railway.app
- **AWS RDS** — aws.amazon.com/rds
- **Google Cloud SQL** — cloud.google.com

---

## ✅ Features

- 🔤 Natural language to SQL / NoSQL / Cypher / Redis commands
- ✏️ Editable generated queries before execution
- 📊 Results table with row count
- ⬇️ CSV export
- 🗂️ Schema explorer — see all tables and columns
- 🕘 Query history — click any past query to reload
- 🔌 Connect / Disconnect database
- 🔒 Mutation queries blocked (INSERT, UPDATE, DELETE, DROP)
- 📁 CSV and SQLite file upload with auto-clear on file removal
- 🔢 5 free queries per session

---

## 🛠️ Tech Stack

| Tool | Purpose |
|---|---|
| **Streamlit** | UI framework |
| **Groq API (openai/gpt-oss-20b)** | Natural language → query generation |
| **SQLite** | Default demo database |
| **Pandas** | Results display and CSV export |
| **python-dotenv** | Environment variable management |
| **psycopg2-binary** | PostgreSQL connection |
| **pymongo** | MongoDB connection |
| **redis** | Redis connection |
| **boto3** | DynamoDB connection |

---

## 📦 Run Locally

### 1. Clone the repo
```bash
git clone https://github.com/bhushan966/QueryMind.git
cd QueryMind
```

### 2. Create virtual environment
```bash
uv venv
.venv\Scripts\activate   # Windows
source .venv/bin/activate # Mac/Linux
```

### 3. Install dependencies
```bash
uv add -r requirements.txt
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

Open http://localhost:8501 — the demo database loads automatically.

---

## 🗃️ Demo Database Schema

Pre-seeded e-commerce SQLite database with 3 tables and 260+ rows:

```sql
customers (customer_id, name, email, city, country, created_at)
products  (product_id, name, category, price, stock_quantity, created_at)
orders    (order_id, customer_id, product_id, quantity, order_total, status, order_date)
```

**Try these queries on the demo:**
- `List all customers from Mumbai`
- `Show top 5 customers by total spend`
- `How many products are out of stock?`
- `Show all orders placed in the last 30 days`
- `Which product category has the highest average price?`

---

## 📁 Project Structure

```
QueryMind/
├── main.py          # Streamlit UI
├── database.py      # DB connections, schema extraction, query execution
├── llm.py           # Groq LLM — natural language → query generation
├── requirements.txt
├── .env             # API keys (never committed)
└── README.md
```

---

## ⚡ Query Speed & Caching

To improve speed for repeated or similar queries I would introduce semantic query caching:

1. **Exact match cache** — hash the NL input, store (sql, result) in Redis. Same question = instant response.
2. **Semantic cache** — embed NL query using sentence transformers, check cosine similarity against cached queries. Similarity > 0.92 = return cached SQL without hitting Groq.
3. **Result TTL** — cache results with a time-to-live (5 minutes) so frequent queries skip the database entirely.

**Trade-offs:** Caching adds memory overhead. Semantic caching can return slightly wrong SQL for similar-but-different queries. TTL caching may serve stale results if data changes frequently. For a read-heavy analytics tool, the speed gains outweigh these trade-offs.

---

## 🔒 Security

- Only `SELECT` queries permitted — mutations (INSERT, UPDATE, DELETE, DROP) blocked at both prompt and execution level
- API keys stored in `.env` locally and Streamlit Secrets in production
- Database credentials never logged or stored permanently
- 5 free queries per session to prevent abuse

---

## 🗺️ Roadmap

- [ ] User authentication
- [ ] Query result caching
- [ ] Natural language error explanation
- [ ] Multi-user support
- [ ] Usage analytics dashboard
- [ ] Self-serve pricing and payments

---

## 👨‍💻 Author

**Bhushan** — Junior AI/ML Engineer
- GitHub: [@bhushan966](https://github.com/bhushan966)
- LinkedIn: [Connect with me](https://www.linkedin.com/in/bhushan-khaire-b12b4923a/)

---

## 📄 License
Copyright (c) 2026 QueryMind. All Rights Reserved.

This project is proprietary software. Viewing the source code
is permitted for evaluation purposes only. Copying, modifying,
distributing, or using this code for commercial purposes without
explicit written permission from the author is strictly prohibited.