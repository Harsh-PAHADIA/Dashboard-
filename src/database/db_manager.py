# SQL Connection & Query logic
import sqlite3
import pandas as pd

DB_PATH = 'data/erp_database.db'

def get_connection():
    """Establish and return a database connection."""
    return sqlite3.connect(DB_PATH)

def fetch_sales_data():
    """Fetch all sales data into a Pandas DataFrame."""
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM sales", conn)
    conn.close()
    df['date'] = pd.to_datetime(df['date'])
    return df

def fetch_production_data():
    """Fetch all production data."""
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM production", conn)
    conn.close()
    df['start_date'] = pd.to_datetime(df['start_date'])
    return df

def fetch_error_logs():
    """Fetch all error logs."""
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM error_logs", conn)
    conn.close()
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    return df