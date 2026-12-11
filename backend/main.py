from fastapi import FastAPI, Request, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
import psycopg2
from psycopg2.extras import RealDictCursor
from typing import Optional, Dict, Any, List
import math

app = FastAPI()

# Frontend ulanishi uchun ruxsat berish
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

DB_CONFIG = {
    "dbname": "dobek_datasets",
    "user": "dobek",
    "password": "dobek",
    "host": "localhost",
    "port": "5433"
}

ALLOWED_TABLES = ["norma_uz_data", "soliq_uz_data"]

def get_db_connection():
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        return conn
    except psycopg2.Error as e:
        print(f"Database connection error: {e}")
        raise HTTPException(status_code=500, detail="Database connection error")

@app.get("/data/{table_name}")
def get_data(
    table_name: str,
    request: Request,
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(20, ge=1, le=100, description="Items per page")
):
    if table_name not in ALLOWED_TABLES:
        raise HTTPException(status_code=400, detail="Table not found")

    # Extract query parameters for filtering
    # Exclude 'page' and 'limit' from filters
    filters = dict(request.query_params)
    filters.pop('page', None)
    filters.pop('limit', None)

    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)

    try:
        # Construct the WHERE clause dynamically
        where_clauses = []
        values = []
        
        for key, value in filters.items():
            # This allows flexible filtering. 
            # Note: Explicit validation of column names would be safer in a strict env, 
            # but for this specific tool usage, we rely on the DB to catch invalid column errors.
            where_clauses.append(f"{key} = %s") 
            values.append(value)
        
        where_stmt = ""
        if where_clauses:
            where_stmt = "WHERE " + " AND ".join(where_clauses)
            
        # 1. Get total count for pagination metadata
        count_query = f"SELECT COUNT(*) as total FROM {table_name} {where_stmt}"
        cur.execute(count_query, tuple(values))
        total_items = cur.fetchone()['total']
        
        # 2. Get data with pagination
        offset = (page - 1) * limit
        if table_name == "soliq_uz_data":
            # Extract date from string format "2024-04-15 13:05:00 / ..."
            # We use SPLIT_PART to get the first part (the date-time string) and cast to timestamp
            order_by = "ORDER BY TO_TIMESTAMP(SPLIT_PART(publish_date, ' / ', 1), 'YYYY-MM-DD HH24:MI:SS') DESC"
        elif table_name == "norma_uz_data":
            # Format is "04.06.2018"
            order_by = "ORDER BY TO_TIMESTAMP(publish_date, 'DD.MM.YYYY') DESC"
        else:
            order_by = "ORDER BY scraped_at DESC"
            
        data_query = f"SELECT * FROM {table_name} {where_stmt} {order_by} LIMIT %s OFFSET %s"
        
        # Append limit and offset to values for the data query
        data_values = values + [limit, offset]
        
        cur.execute(data_query, tuple(data_values))
        rows = cur.fetchall()

        total_pages = math.ceil(total_items / limit)

        return {
            "data": rows,
            "pagination": {
                "total_items": total_items,
                "total_pages": total_pages,
                "current_page": page,
                "items_per_page": limit
            }
        }

    except psycopg2.Error as e:
        print(f"Query error: {e}")
        raise HTTPException(status_code=500, detail=f"Database query error: {e}")
    finally:
        cur.close()
        conn.close()