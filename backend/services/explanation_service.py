import json
from backend.services.llm_service import query_ollama

def explain_sql(sql_query: str, db_type: str = "postgres") -> str:
    """Uses LLM to explain a SQL query."""
    prompt = f"Explain the following {db_type.upper()} query in simple terms for a non-technical user:\n\n{sql_query}"
    raw = query_ollama(prompt)

    # If LLM dev fallback returns JSON (e.g. {"sql": "...", "explanation": "..."}),
    # extract the explanation so the frontend receives plain text.
    if isinstance(raw, str):
        try:
            parsed = json.loads(raw)
            if isinstance(parsed, dict) and "explanation" in parsed:
                return str(parsed["explanation"])
        except json.JSONDecodeError:
            pass

    return str(raw)
