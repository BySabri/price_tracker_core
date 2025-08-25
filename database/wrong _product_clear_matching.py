from bson import ObjectId
from database.db import matched_collection,scraped_collection


def clear_matched_in_scraped_by_site_prices(main_product_id: str, products_col, scraped_products_col):
    """
    products'taki site_prices arrayinden _id'leri alır,
    scraped_products koleksiyonundaki bu id'ye sahip belgelerin matched alanını temizler.
    """
    # 1. Ana ürünü getir
    product = products_col.find_one({"_id": ObjectId(main_product_id)})
    if not product:
        print("Ana ürün bulunamadı.")
        return

    site_prices = product.get("site_prices", [])
    if not site_prices:
        print("site_prices boş.")
        return

    # 2. site_prices içindeki tüm _id'leri al
    scraped_ids = [ObjectId(item["_id"]) for item in site_prices if "_id" in item]

    # 3. scraped_products'ta matched alanını temizle
    result = scraped_products_col.update_many(
        {"_id": {"$in": scraped_ids}},
        {"$unset": {"matched": ""}}  # matched alanını temizle
    )

    print(f"{result.modified_count} scraped_products belgesinde matched temizlendi.")

clear_matched_in_scraped_by_site_prices("", matched_collection, scraped_collection)