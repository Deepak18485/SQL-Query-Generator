import time
import json
import requests
from fastapi import HTTPException
from backend.config import get_settings
from backend.utils.logger import logger


settings = get_settings()


def query_ollama(prompt: str) -> str:
    """Send a prompt to local Ollama API.

    Dev fallback:
    If Ollama is not running, return a deterministic JSON payload so the
    frontend wiring can be tested without LLM infrastructure.
    """
    try:
        logger.info(f"Ollama Request - Prompt length: {len(prompt)} chars")
        start_time = time.time()

        response = requests.post(
            settings.OLLAMA_API_URL,
            json={
                "model": settings.OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False,
                "format": "json",
                "options": {
                    "temperature": 0.0,
                    "num_predict": 200,
                    "num_ctx": 1024
                }
            },
            timeout=120
        )

        duration = time.time() - start_time
        logger.info(f"Ollama Response - Duration: {duration:.2f} seconds")

        response.raise_for_status()
        return response.json().get("response", "")

    except requests.exceptions.ConnectionError:
        logger.error("Ollama API Error: Connection refused - using dev fallback.")

        # Attempt to extract a simple user request line for better explanation.
        fallback_sql = "SELECT * FROM query_history LIMIT 10;"
        return json.dumps({
            "sql": fallback_sql,
            "alternatives": [],
            "explanation": "Dev fallback: Ollama is not running, so this sample query returns recent history rows.",
            "tables": ["query_history"],
            "columns": ["id", "prompt", "generated_sql", "status", "created_at"]
        })

    except requests.exceptions.Timeout:
        logger.error("Ollama API Error: Request timed out - using dev fallback.")
        fallback_sql = "SELECT * FROM query_history LIMIT 10;"
        return json.dumps({
            "sql": fallback_sql,
            "alternatives": [],
            "explanation": "Dev fallback: Ollama timed out, so returning a safe sample query.",
            "tables": ["query_history"],
            "columns": ["id", "prompt", "generated_sql", "status", "created_at"]
        })

    except Exception as e:
        logger.error(f"Ollama API Error: {str(e)} - using dev fallback.")
        fallback_sql = "SELECT * FROM query_history LIMIT 10;"
        return json.dumps({
            "sql": fallback_sql,
            "alternatives": [],
            "explanation": "Dev fallback: LLM processing failed, so returning a safe sample query.",
            "tables": ["query_history"],
            "columns": ["id", "prompt", "generated_sql", "status", "created_at"]
        })



def generate_sql_from_prompt(prompt: str, schema_context: str) -> str:
    """
    Generate SQL from natural language.
    Must return JSON string.
    """
    system_prompt = f"JSON SQL; schema: {schema_context}; request: {prompt}. Return: {{\"sql\": \"...\", \"alternatives\": [], \"explanation\": \"...\", \"tables\": [], \"columns\": []}}"
    return query_ollama(system_prompt)