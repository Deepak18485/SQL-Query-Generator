from fastapi import APIRouter, HTTPException, Query
from backend.services.db_connector import db_connector

router = APIRouter()

@router.get("/connect")
def test_database_connection(db_type: str = Query("postgres", description="Type of database (postgres, mysql)")):
    """Test connection to the specified target database."""
    try:
        success = db_connector.test_connection(db_type)
        if success:
            return {"status": "success", "message": f"Successfully connected to {db_type}"}
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except RuntimeError as re:
        raise HTTPException(status_code=503, detail=str(re))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Unexpected error: {str(e)}")

@router.get("/tables")
def list_database_tables(db_type: str = Query("postgres", description="Type of database (postgres, mysql)")):
    """List all tables in the specified target database."""
    try:
        tables = db_connector.get_tables(db_type)
        return {"tables": tables}
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/schema")
def get_database_schema(db_type: str = Query("postgres", description="Type of database (postgres, mysql)")):
    """Get the full schema metadata for the specified target database."""
    try:
        schema = db_connector.get_schema(db_type)
        return {"schema": schema}
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

from urllib.parse import urlparse

def parse_db_url(url: str):
    try:
        parsed = urlparse(url)
        host = parsed.hostname or "localhost"
        port = parsed.port
        if not port:
            if "mysql" in parsed.scheme:
                port = 3306
            elif "postgres" in parsed.scheme:
                port = 5432
        
        database = parsed.path.lstrip('/')
        user = parsed.username or "root"
        
        return {
            "host": host,
            "port": port,
            "database": database,
            "user": user
        }
    except Exception:
        return {
            "host": "localhost",
            "port": 3306,
            "database": "unknown",
            "user": "root"
        }

@router.get("/config")
def get_database_config(db_type: str = Query("postgres", description="Type of database (postgres, mysql)")):
    """Get dynamic database configuration details for settings view."""
    from backend.config import get_settings
    settings = get_settings()
    
    url = None
    if db_type == "mysql":
        url = settings.MYSQL_URL
    elif db_type == "postgres":
        url = settings.POSTGRES_URL
        
    if not url:
        if db_type == "postgres":
            return {
                "host": "localhost",
                "port": 5432,
                "database": "mydb",
                "user": "username",
                "status": "Disconnected"
            }
        else:
            return {
                "host": settings.DB_HOST,
                "port": settings.DB_PORT,
                "database": settings.DB_NAME,
                "user": settings.DB_USER,
                "status": "Disconnected"
            }
            
    parsed_config = parse_db_url(url)
    
    status = "Disconnected"
    try:
        if db_connector.test_connection(db_type):
            status = "Connected"
    except Exception:
        pass
        
    return {
        **parsed_config,
        "status": status
    }
