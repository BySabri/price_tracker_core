from sentence_transformers import util
import numpy as np
from tqdm import tqdm
import logging
from datetime import datetime
from semi_auto_matcher import compare_and_confirm
from database.db import scraped_collection,matched_collection

# Logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(message)s")



def load_scraped_products():
    """Embedding'i olan tüm ürünleri çek"""
    return list(scraped_collection.find({"embedding": {"$ne": None}}))

def cluster_products(products):
    clusters = []
    used = set()

    for i, prod_i in enumerate(tqdm(products)):
        if prod_i["_id"] in used or prod_i.get("matched") in [True, False]:
            continue

        group = [prod_i]
        used.add(prod_i["_id"])

        emb_i = np.array(prod_i["embedding"])
        name_i = prod_i["display_name"]
        norm_i =  prod_i["normalized_name"]

        matched_any = False

        for j in range(i + 1, len(products)):
            prod_j = products[j]
            if prod_j["_id"] in used or prod_j.get("matched", False):
                continue

            if prod_i["site"] == prod_j["site"]:
                continue

            emb_j = np.array(prod_j["embedding"])
            name_j = prod_j["display_name"]
            norm_j = prod_j["normalized_name"]

            sim = util.cos_sim(emb_i, emb_j).item()

            if sim >= 0.30:
                if compare_and_confirm(name_i, name_j, norm_i, norm_j, emb_i, emb_j):
                    group.append(prod_j)
                    used.add(prod_j["_id"])
                    matched_any = True

                    # matched alanını güncelle
                    scraped_collection.update_one({"_id": prod_j["_id"]}, {"$set": {"matched": True}})

                    print("✅ Gruba eklendi ve kaydedildi.")
                else:
                    print("❌ Gruba eklenmedi.")

        if matched_any:
            # prod_i de eşleştiği için işaretle
            scraped_collection.update_one({"_id": prod_i["_id"]}, {"$set": {"matched": True}})

            # belgeyi oluştur ve kaydet
            doc = build_product_document(group)
            matched_collection.insert_one(doc)
            clusters.append(group)
            print("📦 Grup kaydedildi.")
        else:
            # Hiç eşleşme olmadıysa sadece prod_i'yi işaretle
            scraped_collection.update_one({"_id": prod_i["_id"]}, {"$set": {"matched": False}})
            print("⚠️ Eşleşme bulunamadı, matched=False işaretlendi.")

    return clusters



def build_product_document(group):
    """Eşleşen ürün grubundan 'products' için belge oluştur"""
    normalized_name = group[0]["normalized_name"]
    embeddings = [p["embedding"] for p in group]
    avg_embedding = np.mean(embeddings, axis=0).tolist()

    display_names = list({name for p in group for name in p.get("display_names", [])})

    site_prices = []
    for p in group:
        site_prices.append({
            "site": p["site"],
            "display_name": p.get("display_name", ""),
            "_id": p["_id"],
            "current_price": p["current_price"],
            "stock": p["stock"],
            "price_history": p["price_history"]
        })

    return {
        "normalized_name": normalized_name,
        "embedding": avg_embedding,
        "display_names": display_names,
        "site_prices": site_prices,
        "last_updated": datetime.now().isoformat()
    }

def save_clustered_products(clusters):
    logging.info(f"{len(clusters)} adet grup bulundu. Kaydediliyor...")

    for group in clusters:
        doc = build_product_document(group)
        matched_collection.insert_one(doc)

    logging.info("Tüm gruplar 'products' koleksiyonuna kaydedildi.")

def update_prices():
    """products koleksiyonundaki fiyatları güncelle ve price_history ekle"""
    today = datetime.now().strftime("%d-%m-%Y")

    for product in tqdm(matched_collection.find({})):
        updated_site_prices = []

        for site_price in product["site_prices"]:
            scraped = scraped_collection.find_one({"_id": site_price["_id"]})
            if not scraped:
                updated_site_prices.append(site_price)
                continue

            current_price = scraped["current_price"]
            old_price = site_price["current_price"]

            if current_price != old_price:
                # Yeni fiyatı güncelle
                site_price["current_price"] = current_price
                # Price history'ye ekle
                site_price.setdefault("price_history", []).append({
                    "date": today,
                    "price": current_price
                })
                logging.info(
                    f"{site_price['site']} fiyat değişti: {old_price} -> {current_price}"
                )

            updated_site_prices.append(site_price)

        # Güncellenmiş site_prices'i products koleksiyonuna yaz
        matched_collection.update_one(
            {"_id": product["_id"]},
            {
                "$set": {
                    "site_prices": updated_site_prices,
                    "last_updated": datetime.now().isoformat()
                }
            }
        )

def main():

    logging.info("Eşleşen ürünler gruplanıyor...")
    update_prices()
    products = load_scraped_products()
    clusters = cluster_products(products)

    #products_col.delete_many({})  # Eski ürünleri sil
    save_clustered_products(clusters)

if __name__ == "__main__":
    main()
