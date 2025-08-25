import logging
from sentence_transformers import SentenceTransformer
from tqdm import tqdm
from database.db import scraped_collection

# Log ayarı
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(message)s")

# Modeli yükle
model = SentenceTransformer("sentence-transformers/paraphrase-MiniLM-L6-v2")

def generate_embeddings_for_missing():
    # Embedding'i olmayan ürünleri çek
    missing = list(scraped_collection.find({"embedding": None}))
    logging.info(f"{len(missing)} adet ürünün embedding'i eksik. İşleme başlanıyor...")

    for doc in tqdm(missing):
        try:
            text = doc.get("normalized_name")
            if not text:
                continue

            embedding = model.encode(text, convert_to_numpy=True).tolist()

            scraped_collection.update_one(
                {"_id": doc["_id"]},
                {"$set": {"embedding": embedding}}
            )

        except Exception as e:
            logging.error(f"Hata oluştu: {e}")

    logging.info("Embedding üretimi tamamlandı.")

if __name__ == "__main__":
    generate_embeddings_for_missing()
