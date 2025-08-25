from database.db import scraped_collection

# Eğer işaret için kullandığın alan örneğin "matched" ise:
result = scraped_collection.update_many(
    {"matched": {"$exists": True}},   # matched alanı olanlar
    {"$unset": {"matched": ""}}       # matched alanını kaldır
)

print(f"{result.modified_count} dokümanın 'matched' alanı kaldırıldı.")
