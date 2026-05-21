from typing import List, Dict, Any, Optional
from mysql_util import MySQLUtil


class ProductCategoryDao:
    def __init__(self, db: Optional[MySQLUtil] = None):
        self._db = db or MySQLUtil()

    def create(self, level1_title: str, level2_title: str, level3_title: str,
               level3_url: Optional[str] = None) -> int:
        return self._db.insert("product_categories", {
            "level1_title": level1_title,
            "level2_title": level2_title,
            "level3_title": level3_title,
            "level3_url": level3_url,
        })

    def get_by_id(self, id: int) -> Optional[Dict]:
        return self._db.query_one("SELECT * FROM product_categories WHERE id = %s", (id,))

    def get_all(self) -> List[Dict]:
        return self._db.query_all("SELECT * FROM product_categories ORDER BY id")

    def get_by_level1(self, level1_title: str) -> List[Dict]:
        return self._db.query_all(
            "SELECT * FROM product_categories WHERE level1_title = %s ORDER BY id",
            (level1_title,)
        )

    def get_by_level2(self, level1_title: str, level2_title: str) -> List[Dict]:
        return self._db.query_all(
            "SELECT * FROM product_categories WHERE level1_title = %s AND level2_title = %s ORDER BY id",
            (level1_title, level2_title)
        )

    def get_by_level3(self, level3_title: str) -> Optional[Dict]:
        return self._db.query_one(
            "SELECT * FROM product_categories WHERE level3_title = %s",
            (level3_title,)
        )

    def update_url(self, id: int, level3_url: str) -> int:
        return self._db.update("product_categories", {"level3_url": level3_url}, "id = %s", (id,))

    def delete(self, id: int) -> int:
        return self._db.delete("product_categories", "id = %s", (id,))

    def exists(self, level1_title: str, level2_title: str, level3_title: str) -> bool:
        return self._db.exists(
            "product_categories",
            "level1_title = %s AND level2_title = %s AND level3_title = %s",
            (level1_title, level2_title, level3_title)
        )

    def count(self) -> int:
        return self._db.count("product_categories")

    def close(self):
        self._db.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


if __name__ == "__main__":
    with ProductCategoryDao() as dao:
        print(f"总数: {dao.count()}")
        dao.create("电子产品", "手机", "iPhone 15", "https://example.com/iphone15")
        categories = dao.get_by_level2("电子产品", "手机")
        print(categories)