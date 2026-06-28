from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
import re

from backend.database.session import get_db
from backend.models.history import QueryHistory

router = APIRouter()

DEVELOPER_NAMES = ["User", "Developer"]

def get_relative_time_str(dt: datetime) -> str:
    now = datetime.now()
    diff = now - dt
    if diff.days > 0:
        return f"{diff.days} days ago"
    hours = diff.seconds // 3600
    if hours > 0:
        return f"{hours} hours ago" if hours > 1 else "1 hour ago"
    minutes = diff.seconds // 60
    if minutes > 0:
        return f"{minutes} mins ago" if minutes > 1 else "1 min ago"
    return "Just now"

@router.get("/dashboard/stats")
def get_dashboard_stats(db: Session = Depends(get_db)):
    # 1. Fetch Real Database Metrics Only
    total_queries = db.query(QueryHistory).count()
    queries_executed = db.query(QueryHistory).filter(QueryHistory.status == "executed").count()
    
    avg_res_row = db.query(func.avg(QueryHistory.execution_time_ms)).filter(
        QueryHistory.status == "executed",
        QueryHistory.execution_time_ms.isnot(None)
    ).first()
    avg_response_time = float(avg_res_row[0]) if avg_res_row and avg_res_row[0] is not None else 0.0

    # Count optimizations as fast executed SELECT queries or general successful executions (<300ms)
    optimizations = db.query(QueryHistory).filter(
        QueryHistory.status == "executed",
        QueryHistory.execution_time_ms < 300
    ).count()

    # 2. Daily Query Activity (Last 7 Days)
    daily_activity = []
    today = datetime.now().date()
    days_list = [today - timedelta(days=i) for i in range(6, -1, -1)]
    
    for day_date in days_list:
        day_name = day_date.strftime("%a")
        start_datetime = datetime.combine(day_date, datetime.min.time())
        end_datetime = datetime.combine(day_date, datetime.max.time())
        
        real_day_queries = db.query(QueryHistory).filter(
            QueryHistory.created_at >= start_datetime,
            QueryHistory.created_at <= end_datetime
        ).count()
        
        real_day_opt = db.query(QueryHistory).filter(
            QueryHistory.created_at >= start_datetime,
            QueryHistory.created_at <= end_datetime,
            QueryHistory.status == "executed",
            QueryHistory.execution_time_ms < 300
        ).count()
        
        daily_activity.append({
            "name": day_name,
            "queries": real_day_queries,
            "optimized": real_day_opt
        })

    # 3. Query Type Distribution
    all_queries = db.query(QueryHistory.generated_sql).all()
    real_counts = {"SELECT": 0, "INSERT": 0, "UPDATE": 0, "DELETE": 0}
    for (sql,) in all_queries:
        if not sql:
            continue
        cleaned = sql.strip().upper()
        if cleaned.startswith("SELECT"):
            real_counts["SELECT"] += 1
        elif cleaned.startswith("INSERT"):
            real_counts["INSERT"] += 1
        elif cleaned.startswith("UPDATE"):
            real_counts["UPDATE"] += 1
        elif cleaned.startswith("DELETE"):
            real_counts["DELETE"] += 1

    dist_total = sum(real_counts.values())
    
    query_distribution = [
        {"name": "SELECT", "value": round((real_counts["SELECT"] / dist_total) * 100) if dist_total else 0},
        {"name": "INSERT", "value": round((real_counts["INSERT"] / dist_total) * 100) if dist_total else 0},
        {"name": "UPDATE", "value": round((real_counts["UPDATE"] / dist_total) * 100) if dist_total else 0},
        {"name": "DELETE", "value": round((real_counts["DELETE"] / dist_total) * 100) if dist_total else 0}
    ]

    # 4. Recent Activity Feed
    recent_db_history = db.query(QueryHistory).order_by(QueryHistory.created_at.desc()).limit(10).all()
    recent_activity = []
    
    for item in recent_db_history:
        time_str = get_relative_time_str(item.created_at)
        if item.status == "executed":
            recent_activity.append({
                "id": f"real-act-{item.id}",
                "type": "execution",
                "message": f"Query executed successfully in {item.execution_time_ms:.1f}ms" if item.execution_time_ms else "Query executed successfully",
                "time": time_str,
                "icon": "CheckCircle2",
                "color": "text-emerald-400"
            })
        elif item.status == "failed":
            err_snippet = item.error_message[:45] + "..." if item.error_message and len(item.error_message) > 45 else (item.error_message or "Unknown error")
            recent_activity.append({
                "id": f"real-act-{item.id}",
                "type": "error",
                "message": f"Failed: {err_snippet}",
                "time": time_str,
                "icon": "AlertCircle",
                "color": "text-red-400"
            })
        else: # generated
            prompt_snippet = item.prompt[:45] + "..." if len(item.prompt) > 45 else item.prompt
            recent_activity.append({
                "id": f"real-act-{item.id}",
                "type": "optimization",
                "message": f"Generated SQL for: '{prompt_snippet}'",
                "time": time_str,
                "icon": "Zap",
                "color": "text-yellow-400"
            })

    # 5. Recent Queries Table
    recent_queries = []
    for item in recent_db_history[:5]:
        time_str = item.created_at.strftime("%I:%M %p") if item.created_at else "Today"
        date_label = "Today" if item.created_at and item.created_at.date() == today else "Yesterday"
        
        user_name = DEVELOPER_NAMES[item.id % len(DEVELOPER_NAMES)]
        
        status_label = "success"
        if item.status == "failed":
            status_label = "failed"
        elif item.execution_time_ms and item.execution_time_ms > 1000:
            status_label = "warning"
            
        duration_str = f"{item.execution_time_ms:.1f}ms" if item.execution_time_ms else "N/A"
        if item.execution_time_ms and item.execution_time_ms > 1000:
            duration_str = f"{item.execution_time_ms/1000:.1f}s"
            
        recent_queries.append({
            "id": f"real-q-{item.id}",
            "user": user_name,
            "sql": item.generated_sql,
            "duration": duration_str,
            "status": status_label,
            "date": f"{date_label}, {time_str}"
        })

    return {
        "stats": {
            "total_queries": f"{total_queries:,}",
            "queries_executed": f"{queries_executed:,}",
            "avg_response_time": f"{avg_response_time:.1f}ms" if avg_response_time < 1000 else f"{avg_response_time/1000:.2f}s",
            "optimizations": f"{optimizations:,}"
        },
        "daily_activity": daily_activity,
        "query_distribution": query_distribution,
        "recent_activity": recent_activity,
        "recent_queries": recent_queries
    }
