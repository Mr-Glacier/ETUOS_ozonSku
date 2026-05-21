import pymysql
from contextlib import contextmanager
from typing import List, Dict, Any, Optional, Tuple


DB_CONFIG = {
    "host": "192.168.0.210",
    "port": 33060,
    "user": "root",
    "password": "yMFFxo5H5mxv7meQxc8B",
    "database": "ozon",
    "charset": "utf8mb4",
}


class MySQLUtil:
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or DB_CONFIG
        self._connection: Optional[pymysql.Connection] = None

    def _get_connection(self) -> pymysql.Connection:
        if self._connection is None or not self._connection.open:
            self._connection = pymysql.connect(**self.config)
        return self._connection

    def close(self):
        if self._connection and self._connection.open:
            self._connection.close()
            self._connection = None

    @contextmanager
    def get_cursor(self, dictionary: bool = True):
        connection = self._get_connection()
        cursor = connection.cursor(pymysql.cursors.DictCursor if dictionary else None)
        try:
            yield cursor
            connection.commit()
        except Exception as e:
            connection.rollback()
            raise e
        finally:
            cursor.close()

    def execute(self, sql: str, params: Optional[Tuple] = None) -> int:
        with self.get_cursor() as cursor:
            cursor.execute(sql, params)
            return cursor.rowcount

    def query_one(self, sql: str, params: Optional[Tuple] = None) -> Optional[Dict]:
        with self.get_cursor() as cursor:
            cursor.execute(sql, params)
            return cursor.fetchone()

    def query_all(self, sql: str, params: Optional[Tuple] = None) -> List[Dict]:
        with self.get_cursor() as cursor:
            cursor.execute(sql, params)
            return cursor.fetchall()

    def query_value(self, sql: str, params: Optional[Tuple] = None) -> Any:
        row = self.query_one(sql, params)
        return list(row.values())[0] if row else None

    def insert(self, table: str, data: Dict[str, Any]) -> int:
        columns = ", ".join(data.keys())
        placeholders = ", ".join(["%s"] * len(data))
        sql = f"INSERT INTO {table} ({columns}) VALUES ({placeholders})"
        with self.get_cursor() as cursor:
            cursor.execute(sql, tuple(data.values()))
            return cursor.lastrowid

    def insert_many(self, table: str, columns: List[str], values: List[Tuple]) -> int:
        col_str = ", ".join(columns)
        placeholders = ", ".join(["%s"] * len(columns))
        sql = f"INSERT INTO {table} ({col_str}) VALUES ({placeholders})"
        with self.get_cursor() as cursor:
            cursor.executemany(sql, values)
            return cursor.rowcount

    def update(self, table: str, data: Dict[str, Any], where: str, where_params: Optional[Tuple] = None) -> int:
        set_clause = ", ".join([f"{k} = %s" for k in data.keys()])
        sql = f"UPDATE {table} SET {set_clause} WHERE {where}"
        params = tuple(data.values()) + (where_params if where_params else ())
        return self.execute(sql, params)

    def delete(self, table: str, where: str, where_params: Optional[Tuple] = None) -> int:
        sql = f"DELETE FROM {table} WHERE {where}"
        return self.execute(sql, where_params)

    def exists(self, table: str, where: str, where_params: Optional[Tuple] = None) -> bool:
        sql = f"SELECT 1 FROM {table} WHERE {where} LIMIT 1"
        return self.query_one(sql, where_params) is not None

    def count(self, table: str, where: str = "1=1", where_params: Optional[Tuple] = None) -> int:
        sql = f"SELECT COUNT(*) as cnt FROM {table} WHERE {where}"
        return self.query_value(sql, where_params) or 0

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


if __name__ == "__main__":
    with MySQLUtil() as db:
        db.execute("CREATE TABLE IF NOT EXISTS test (id INT AUTO_INCREMENT PRIMARY KEY, name VARCHAR(50))")
        db.insert("test", {"name": "test1"})
        print(db.query_all("SELECT * FROM test"))
        db.execute("DROP TABLE test")