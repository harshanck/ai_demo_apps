import sqlite3
import json
from typing import Any, Dict, List, Optional, Tuple

SELECT_LIKE_STATEMENTS = {"SELECT", "PRAGMA", "EXPLAIN", "WITH"}


class SQLiteClient:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.connection: Optional[sqlite3.Connection] = None
        self.cursor: Optional[sqlite3.Cursor] = None

    def connect(self):
        if self.connection is None:
            self.connection = sqlite3.connect(self.db_path)
            self.connection.row_factory = sqlite3.Row
            self.cursor = self.connection.cursor()

    def close(self):
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()
        self.cursor = None
        self.connection = None

    def _ensure_select_query(self, query: str) -> None:
        head = query.lstrip().split(None, 1)[0].upper() if query else ""
        if head not in SELECT_LIKE_STATEMENTS:
            raise ValueError("Only SELECT-like queries are allowed in SQLiteClient")

    def execute(self, query: str, params: Tuple[Any, ...] = ()) -> List[Dict[str, Any]]:
        self._ensure_select_query(query)
        self.connect()
        self.cursor.execute(query, params)
        rows = self.cursor.fetchall()
        return [dict(row) for row in rows]

    def fetch_one(
        self, query: str, params: Tuple[Any, ...] = ()
    ) -> Optional[Dict[str, Any]]:
        self._ensure_select_query(query)
        self.connect()
        self.cursor.execute(query, params)
        row = self.cursor.fetchone()
        return dict(row) if row else None

    def get_schema(self) -> str:
        self.connect()
        schema = {"tables": []}
        self.cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
        )
        tables = self.cursor.fetchall()

        for table in tables:
            table_name = table["name"]
            self.cursor.execute(f"PRAGMA table_info('{table_name}')")
            columns = self.cursor.fetchall()
            column_list = [
                {"name": col["name"], "type": col["type"]} for col in columns
            ]
            schema["tables"].append({"table_name": table_name, "columns": column_list})

        return json.dumps(schema["tables"], ensure_ascii=False)

    def __enter__(self):
        self.connect()
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()
