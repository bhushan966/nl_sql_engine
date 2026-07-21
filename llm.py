"""
llm.py
------
Converts natural language to the correct query language for any supported database.
Supported: SQLite, MySQL, PostgreSQL, MSSQL, Oracle, CockroachDB, BigQuery, Snowflake,
           MongoDB, Redis, DynamoDB, Cassandra, Elasticsearch, Neo4j, Turso, CSV/Excel
"""

import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))


def generate_query(natural_language: str, db_type: str, schema_info: dict) -> dict:
    if not natural_language or len(natural_language.strip()) < 5:
        return {"query": None, "error": "⚠️ Please describe what data you need in more detail."}

    # ── Format schema context ─────────────────────────────────────────────────
    if db_type in ["SQLite","MySQL","PostgreSQL","MSSQL","Oracle","CockroachDB",
                   "BigQuery","Snowflake","Turso","CSV/Excel"]:
        lines = []
        for table, info in schema_info.items():
            cols = ", ".join(f"{c['name']} ({c['type']})" for c in info["columns"])
            lines.append(f"- {table}: {cols}")
        schema_text = "Tables and columns:\n" + "\n".join(lines)

    elif db_type == "MongoDB":
        lines = []
        for col, info in schema_info.items():
            fields = ", ".join(f"{c['name']}: {c['type']}" for c in info["columns"])
            lines.append(f"- {col}: {{{fields}}}")
        schema_text = "Collections and fields:\n" + "\n".join(lines)

    elif db_type == "Redis":
        lines = []
        for prefix, info in schema_info.items():
            fields = ", ".join(c["name"] for c in info["columns"])
            lines.append(f"- Key prefix '{prefix}': {fields} ({info['row_count']} keys)")
        schema_text = "Redis key groups:\n" + "\n".join(lines)

    elif db_type == "DynamoDB":
        lines = []
        for table, info in schema_info.items():
            attrs = ", ".join(f"{c['name']} ({c['type']})" for c in info["columns"])
            lines.append(f"- {table}: {attrs}")
        schema_text = "DynamoDB tables and key attributes:\n" + "\n".join(lines)

    elif db_type == "Cassandra":
        lines = []
        for table, info in schema_info.items():
            cols = ", ".join(f"{c['name']} ({c['type']})" for c in info["columns"])
            lines.append(f"- {table}: {cols}")
        schema_text = "Cassandra tables and columns:\n" + "\n".join(lines)

    elif db_type == "Elasticsearch":
        index_name = list(schema_info.keys())[0] if schema_info else "index"
        fields = ", ".join(f"{c['name']}: {c['type']}" for c in schema_info.get(index_name,{}).get("columns",[]))
        schema_text = f"Elasticsearch index '{index_name}' fields: {fields}"

    elif db_type == "Neo4j":
        lines = []
        for label, info in schema_info.items():
            props = ", ".join(c["name"] for c in info["columns"])
            lines.append(f"- Label '{label}': {props}")
        schema_text = "Neo4j node labels and properties:\n" + "\n".join(lines)

    else:
        schema_text = "No schema available."

    # ── Build system prompt per DB type ──────────────────────────────────────

    if db_type in ["SQLite", "Turso", "CSV/Excel"]:
        system_prompt = f"""You are an expert SQLite query generator.
Convert natural language to valid SQLite SQL.

{schema_text}

Rules:
1. Return ONLY the raw SQL — no markdown, no backticks, no explanation
2. Use exact table and column names from the schema
3. Add LIMIT 100 if no limit specified
4. Only SELECT queries — never INSERT, UPDATE, DELETE, DROP
"""

    elif db_type == "CockroachDB":
        system_prompt = f"""You are an expert CockroachDB SQL query generator (PostgreSQL-compatible).
Convert natural language to valid CockroachDB SQL.

{schema_text}

Rules:
1. Return ONLY the raw SQL — no markdown, no backticks, no explanation
2. Use exact table and column names from the schema
3. Add LIMIT 100 if no limit specified
4. Only SELECT queries — never write operations
"""

    elif db_type == "MySQL":
        system_prompt = f"""You are an expert MySQL query generator.
Convert natural language to valid MySQL SQL.

{schema_text}

Rules:
1. Return ONLY the raw SQL — no markdown, no backticks, no explanation
2. Use exact table and column names — wrap in backticks if needed
3. Add LIMIT 100 if no limit specified
4. Only SELECT queries — never write operations
"""

    elif db_type == "PostgreSQL":
        system_prompt = f"""You are an expert PostgreSQL query generator.
Convert natural language to valid PostgreSQL SQL.

{schema_text}

Rules:
1. Return ONLY the raw SQL — no markdown, no backticks, no explanation
2. Use exact table and column names from the schema
3. Add LIMIT 100 if no limit specified
4. Only SELECT queries — never write operations
"""

    elif db_type == "MSSQL":
        system_prompt = f"""You are an expert Microsoft SQL Server (T-SQL) query generator.
Convert natural language to valid T-SQL.

{schema_text}

Rules:
1. Return ONLY the raw T-SQL — no markdown, no backticks, no explanation
2. Use SELECT TOP 100 instead of LIMIT 100
3. Only SELECT queries — never write operations
"""

    elif db_type == "Oracle":
        system_prompt = f"""You are an expert Oracle SQL query generator.
Convert natural language to valid Oracle SQL.

{schema_text}

Rules:
1. Return ONLY the raw SQL — no markdown, no backticks, no explanation
2. Use FETCH FIRST 100 ROWS ONLY instead of LIMIT
3. Only SELECT queries — never write operations
"""

    elif db_type in ["BigQuery"]:
        system_prompt = f"""You are an expert Google BigQuery SQL query generator.
Convert natural language to valid BigQuery Standard SQL.

{schema_text}

Rules:
1. Return ONLY the raw SQL — no markdown, no backticks, no explanation
2. Use LIMIT 100 if no limit specified
3. Only SELECT queries — never write operations
"""

    elif db_type == "Snowflake":
        system_prompt = f"""You are an expert Snowflake SQL query generator.
Convert natural language to valid Snowflake SQL.

{schema_text}

Rules:
1. Return ONLY the raw SQL — no markdown, no backticks, no explanation
2. Use LIMIT 100 if no limit specified
3. Only SELECT queries — never write operations
"""

    elif db_type == "MongoDB":
        system_prompt = f"""You are an expert MongoDB query generator.
Convert natural language to a valid MongoDB query in JSON format.

{schema_text}

Rules:
1. Return ONLY a valid JSON object — no markdown, no explanation
2. JSON must have:
   - "collection": name of the collection
   - "action": "find" or "aggregate"
   - For find: "filter", "projection" (optional), "sort" (optional), "limit" (default 100)
   - For aggregate: "pipeline" array
3. Use valid MongoDB operators ($gt, $match, $group, $sum, etc.)
4. No write stages ($out, $merge)

Example:
{{"collection":"products","action":"find","filter":{{"category":"Electronics"}},"sort":{{"price":-1}},"limit":100}}
"""

    elif db_type == "Redis":
        system_prompt = f"""You are an expert Redis command generator.
Convert natural language to a single valid Redis command.

{schema_text}

Rules:
1. Return ONLY the raw Redis command — no markdown, no explanation
2. Use read-only commands: KEYS, GET, HGETALL, HGET, LRANGE, SMEMBERS, ZRANGE, ZSCORE, TYPE
3. Never use: SET, DEL, EXPIRE, FLUSHDB, FLUSHALL or any write command
4. Format: COMMAND key [args]

Examples:
- "Get all keys" → KEYS *
- "Get user:1 hash fields" → HGETALL user:1
- "List all product keys" → KEYS product:*
"""

    elif db_type == "DynamoDB":
        system_prompt = f"""You are an expert Amazon DynamoDB query generator.
Convert natural language to a DynamoDB operation JSON.

{schema_text}

Rules:
1. Return ONLY a valid JSON object — no markdown, no explanation
2. JSON must have:
   - "table": DynamoDB table name
   - "action": "scan" or "query"
   - "limit": number (default 100)
   - "filter_expression" (optional): for scan filtering
   - "key_condition" (optional): for query operations
3. Only scan and query — no write operations

Example:
{{"table":"orders","action":"scan","limit":100}}
"""

    elif db_type == "Cassandra":
        system_prompt = f"""You are an expert Apache Cassandra CQL query generator.
Convert natural language to valid CQL (Cassandra Query Language).

{schema_text}

Rules:
1. Return ONLY the raw CQL — no markdown, no backticks, no explanation
2. Use exact table and column names from the schema
3. Add LIMIT 100 if no limit specified
4. Only SELECT queries — never INSERT, UPDATE, DELETE, DROP, ALTER
5. CQL does not support JOINs — use single table queries only
"""

    elif db_type == "Elasticsearch":
        index_name = list(schema_info.keys())[0] if schema_info else "index"
        system_prompt = f"""You are an expert Elasticsearch Query DSL generator.
Convert natural language to a valid Elasticsearch search query JSON.

{schema_text}

Rules:
1. Return ONLY a valid JSON object (the search body) — no markdown, no explanation
2. Use correct Query DSL syntax
3. Set "size": 100 as default limit
4. No index names in the JSON root — only the query body

Example:
{{"query":{{"match":{{"category":"Electronics"}}}},"size":100}}
"""

    elif db_type == "Neo4j":
        system_prompt = f"""You are an expert Neo4j Cypher query generator.
Convert natural language to valid Cypher.

{schema_text}

Rules:
1. Return ONLY the raw Cypher — no markdown, no backticks, no explanation
2. Use correct node labels and property names from the schema
3. Add LIMIT 100 if no limit specified
4. Only MATCH/RETURN queries — never CREATE, MERGE, DELETE, SET, REMOVE
"""

    else:
        return {"query": None, "error": f"❌ Unsupported database type: {db_type}"}

    # ── Call LLM ─────────────────────────────────────────────────────────────
    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": natural_language.strip()}
            ],
            temperature=0.1,
            max_tokens=500,
        )
        query = response.choices[0].message.content.strip()
        for tag in ["```json","```sql","```cql","```cypher","```redis","```"]:
            query = query.replace(tag, "")
        return {"query": query.strip(), "error": None}

    except Exception as e:
        return {"query": None, "error": f"❌ LLM error: {str(e)}"}


# Backward compatibility
def generate_sql(natural_language: str) -> dict:
    from database import get_schema_info
    res = generate_query(natural_language, "SQLite", get_schema_info())
    return {"sql": res["query"], "error": res["error"]}
