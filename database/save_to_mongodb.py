from database.db import mongo_url,mongo_db,scraped_collection
from datetime import datetime
import re


class ProductSaver:
    def __init__(self):
        self.client = mongo_url
        self.db = mongo_db
        self.collection = scraped_collection
        self._ensure_indexes()

    def _ensure_indexes(self):
        self.collection.create_index("normalized_name")
        self.collection.create_index("site")
        self.collection.create_index([("normalized_name", 1), ("site", 1)],unique=True)
        self.collection.create_index("price_history.date")

    def normalize_name(self, name: str) -> str:
        name = name.lower()
        name = re.sub(r"[^a-z0-9\s]", "", name)
        tokens = name.split()
        return " ".join(tokens)

    def save(self, site: str, product_name: str, price: float, stock: bool):
        normalized = self.normalize_name(product_name)
        today = datetime.now().date().isoformat()

        existing = self.collection.find_one({
            "site": site,
            "normalized_name": normalized
        })

        if existing:
            current_price = existing.get("current_price")
            current_stock = existing.get("stock")
            if int(current_price) != int(price) or current_stock != stock:
                print(f"[{site}] Fiyat veya Stock güncellendi: {current_price} → {price} : {current_stock} → {stock}")
                self.collection.update_one(
                    {"_id": existing["_id"]},
                    {
                        "$set": {
                            "current_price": price,
                            "last_scraped": datetime.now().isoformat(),
                            "stock": stock
                        },
                        "$push": {
                            "price_history": {
                                "date": today,
                                "price": price
                            }
                        },
                        "$addToSet": {
                            "display_names": product_name
                        }
                    }
                )
            else:
                print(f"[{site}] Fiyat aynı, işlem yapılmadı.")
        else:
            print(f"[{site}] Yeni ürün eklendi: {product_name}")
            self.collection.insert_one({
                "site": site,
                "display_name": product_name,
                "display_names": [product_name],
                "normalized_name": normalized,
                "current_price": price,
                "price_history": [
                    {"date": today, "price": price}
                ],
                "last_scraped": datetime.now().isoformat(),
                "stock": stock,
                "embedding": None
            })
