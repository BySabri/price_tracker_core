import asyncio
import random

class ScrapingUtils:
    @staticmethod
    async def process_category_links(category_links, base_url, unique_products, scrape_func):
        semaphore = asyncio.Semaphore(5)

        async def scrape_with_limit(category_url):
            async with semaphore:
                if not category_url or " " in category_url or len(category_url) < 5:
                    print(f"⚠️ Hatalı kategori linki atlandı: {category_url}")
                    return

                full_url = category_url if category_url.startswith("http") else base_url.rstrip("/") + "/" + category_url.lstrip("/")

                if not any(domain in full_url for domain in [".com", ".net", ".org"]):
                    print(f"⚠️ Geçersiz domain, atlandı: {full_url}")
                    return

                print(f"\n### Kategori: {full_url} ###\n")
                await scrape_func(full_url, unique_products)
                await asyncio.sleep(random.uniform(2, 3))

        tasks = [scrape_with_limit(category_url) for category_url in category_links]
        await asyncio.gather(*tasks)