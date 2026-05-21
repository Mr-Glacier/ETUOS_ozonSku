from typing import List, Dict, Any, Optional
from mysql_util import MySQLUtil
import json


class OzonProductDao:
    def __init__(self, db: Optional[MySQLUtil] = None):
        self._db = db or MySQLUtil()

    def _prepare_data(self, data: Dict) -> Dict:
        mapping = {
            "current_price": "current_price",
            "original_price": "original_price",
            "discount": "discount",
            "title": "title",
            "rating": "rating",
            "review_count": "review_count",
            "category": "category",
            "brand": "brand",
            "rfbs_commission": "rfbs_commission",
            "fbp_commission": "fbp_commission",
            "monthly_sales": "monthly_sales",
            "monthly_revenue": "monthly_revenue",
            "daily_sales": "daily_sales",
            "daily_revenue": "daily_revenue",
            "monthly_sales_trend": "monthly_sales_trend",
            "card_views": "card_views",
            "card_add_to_cart_rate": "card_add_to_cart_rate",
            "search_views": "search_views",
            "search_add_to_cart_rate": "search_add_to_cart_rate",
            "click_rate": "click_rate",
            "promotion_days": "promotion_days",
            "promotion_discount": "promotion_discount",
            "promotion_conversion_rate": "promotion_conversion_rate",
            "paid_promotion_days": "paid_promotion_days",
            "ad_share": "ad_share",
            "conversion_rate": "conversion_rate",
            "return_cancel_rate": "return_cancel_rate",
            "avg_price": "avg_price",
            "package_weight": "package_weight",
            "dimensions": "dimensions",
            "shipping_mode": "shipping_mode",
            "competitors": "competitors",
            "lowest_competitor_price": "lowest_competitor_price",
            "listing_date": "listing_date",
            "sku": "sku",
            "source_url": "source_url",
        }
        result = {}
        for k, v in mapping.items():
            if k in data and data[k] is not None:
                value = data[k]
                if isinstance(value, (dict, list)):
                    result[v] = json.dumps(value, ensure_ascii=False)
                else:
                    result[v] = str(value)
        
        if 'title' not in result or not result['title']:
            result['title'] = data.get('sku', 'Unknown')
        
        return result

    def save(self, product: Dict, source_url: str = "") -> int:
        data = self._prepare_data(product)
        if source_url:
            data['source_url'] = source_url
        return self._db.insert("ozon_products", data)

    def save_batch(self, products: List[Dict], source_url: str = "") -> int:
        count = 0
        for p in products:
            try:
                self.save(p, source_url)
                count += 1
            except Exception as e:
                print(f"保存失败: {e}")
        return count

    def get_by_id(self, id: int) -> Optional[Dict]:
        return self._db.query_one("SELECT * FROM ozon_products WHERE id = %s", (id,))

    def get_by_product_id(self, product_id: str) -> Optional[Dict]:
        return self._db.query_one("SELECT * FROM ozon_products WHERE product_id = %s", (product_id,))

    def get_all(self, limit: int = 1000) -> List[Dict]:
        return self._db.query_all(f"SELECT * FROM ozon_products ORDER BY id LIMIT {limit}")

    def get_by_brand(self, brand: str) -> List[Dict]:
        return self._db.query_all("SELECT * FROM ozon_products WHERE brand = %s", (brand,))

    def get_by_category(self, category: str) -> List[Dict]:
        return self._db.query_all("SELECT * FROM ozon_products WHERE category = %s", (category,))

    def delete(self, id: int) -> int:
        return self._db.delete("ozon_products", "id = %s", (id,))

    def delete_by_product_id(self, product_id: str) -> int:
        return self._db.delete("ozon_products", "product_id = %s", (product_id,))

    def exists(self, product_id: str) -> bool:
        return self._db.exists("ozon_products", "product_id = %s", (product_id,))

    def count(self) -> int:
        return self._db.count("ozon_products")

    def close(self):
        self._db.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


if __name__ == "__main__":
    with OzonProductDao() as dao:
        print(f"总数: {dao.count()}")
        products = dao.get_all(limit=5)
        for p in products:
            print(p)