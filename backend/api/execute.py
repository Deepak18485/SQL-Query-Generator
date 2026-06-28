from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.schemas.request import ExecuteQueryRequest
from backend.schemas.response import ExecuteQueryResponse
from backend.services.execution_service import execute_sql
from backend.services.validation_service import validate_sql
from backend.database.session import get_db
from backend.config import get_settings
from backend.services.db_connector import db_connector

router = APIRouter()
settings = get_settings()

from backend.models.history import QueryHistory

@router.post("/execute-query", response_model=ExecuteQueryResponse)
def execute_query(request: ExecuteQueryRequest, db: Session = Depends(get_db)):
    if not settings.ALLOW_EXECUTION:
        raise HTTPException(status_code=403, detail="Query execution is disabled globally.")
        
    # Double-check validation before execution
    is_valid, errors = validate_sql(request.sql_query)
    if not is_valid:
        raise HTTPException(status_code=400, detail=f"Query failed validation before execution: {errors}")
        
    status = "success"
    exec_time = None
    columns = []
    rows = []
    error_message = None

    try:
        engine = db_connector.get_engine(request.db_type)
        columns, rows, exec_time = execute_sql(engine, request.sql_query, request.db_type, settings.MAX_ROWS_RETURNED)
    except Exception as e:
        status = "error"
        error_message = str(e)

    # Track execution in history
    try:
        # Try to find the most recent generated history item matching the SQL
        history_item = db.query(QueryHistory).filter(
            QueryHistory.generated_sql == request.sql_query,
            QueryHistory.status == "generated"
        ).order_by(QueryHistory.created_at.desc()).first()

        if history_item:
            history_item.status = "executed" if status == "success" else "failed"
            history_item.execution_time_ms = exec_time
            if error_message:
                history_item.error_message = error_message
        else:
            # Create a new history record for direct execution
            history_item = QueryHistory(
                prompt="Direct/Manual Execution",
                generated_sql=request.sql_query,
                execution_time_ms=exec_time,
                status="executed" if status == "success" else "failed",
                error_message=error_message
            )
            db.add(history_item)
        db.commit()
    except Exception as db_err:
        # Log error but don't fail the request
        import logging
        logging.getLogger("uvicorn").error(f"Failed to update query history: {str(db_err)}")

    if status == "success":
        return ExecuteQueryResponse(
            status="success",
            columns=columns,
            rows=rows,
            execution_time_ms=exec_time
        )
    else:
        return ExecuteQueryResponse(
            status="error",
            error=error_message
        )
