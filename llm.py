import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

SCHEMA = """
Tables in the database:

1. customers (customer_id, name, email, city, country, created_at)
2. products (product_id, name, category, price, stock_quantity, created_at)
3. orders (order_id, customer_id, product_id, quantity, order_total, status, order_date)

Relationships:
- orders.customer_id → customers.customer_id
- orders.product_id → products.product_id
"""

SYSTEM_PROMPT = f"""You are an expert SQL query generator for a SQLite database.
Convert natural language to valid SQLite SQL queries.

{SCHEMA}

Rules:
1. Return ONLY the raw SQL query — no explanation, no markdown, no backticks
2. Use correct table and column names exactly as defined
3. Use SQLite syntax only
4. Add LIMIT 100 if no limit specified
5. Never generate INSERT, UPDATE, DELETE, DROP — only SELECT
"""

def generate_sql(natural_language: str) -> dict:
    if not natural_language or len(natural_language.strip()) < 5:
        return {"sql": None, "error": "⚠️ Please describe what data you need in more detail."}
    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": natural_language.strip()}
            ],
            temperature=0.1,
            max_tokens=500,
        )
        sql = response.choices[0].message.content.strip()
        sql = sql.replace("```sql", "").replace("```", "").strip()
        return {"sql": sql, "error": None}
    except Exception as e:
        return {"sql": None, "error": f"❌ LLM error: {str(e)}"}