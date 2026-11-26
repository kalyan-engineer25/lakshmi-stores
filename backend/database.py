import sqlite3
import os
from pathlib import Path
from backend.config import DB_PATH

def get_connection():
    """Get a connection to the SQLite database with row factory and foreign keys."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA journal_mode = WAL;")
    return conn

def init_db():
    """Initialize the database schema from schema.sql."""
    schema_path = Path(__file__).resolve().parent / 'schema.sql'
    with open(schema_path, 'r', encoding='utf-8') as f:
        sql_script = f.read()
    
    conn = get_connection()
    try:
        conn.executescript(sql_script)
        conn.commit()
    finally:
        conn.close()

def query_all(sql, params=()):
    """Execute a SELECT query and return all rows as dicts."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(sql, params)
        rows = cur.fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()

def query_one(sql, params=()):
    """Execute a SELECT query and return a single row as dict or None."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(sql, params)
        row = cur.fetchone()
        return dict(row) if row else None
    finally:
        conn.close()

def execute(sql, params=()):
    """Execute an INSERT, UPDATE, or DELETE query and return lastrowid or affected rows."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(sql, params)
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()

def execute_many(sql, seq_of_params):
    """Execute many statements in a single batch."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.executemany(sql, seq_of_params)
        conn.commit()
    finally:
        conn.close()

def transaction(operations):
    """
    Execute a list of (sql, params) tuples within a single transaction.
    Rolls back automatically on failure.
    """
    conn = get_connection()
    try:
        cur = conn.cursor()
        for sql, params in operations:
            cur.execute(sql, params)
        conn.commit()
        return True
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()
