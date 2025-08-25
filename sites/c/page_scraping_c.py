import aiohttp
from bs4 import BeautifulSoup
import asyncio
import random

class PageScraper:
    @staticmethod
    async def scraping(url):
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36",
            "Accept-Language": "en-US,en;q=0.9",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9",
            "Connection": "keep-alive"
        }
        unique_products = set()

        for attempt in range(3):  # Maksimum 3 deneme
            try:
                timeout = aiohttp.ClientTimeout(total=30)
                async with aiohttp.ClientSession(headers=headers, timeout=timeout) as session:
                    async with session.get(url) as response:
                        if response.status != 200:
                            print(f"🚫 Hata: {response.status} kodu ile cevap alındı. (Deneme {attempt + 1}/3)")
                            if response.status in (429, 403):  # Too Many Requests veya Forbidden
                                print("⚠️ IP engellemesi algılandı, daha uzun bekleniyor...")
                                await asyncio.sleep(random.uniform(10, 20))  # Uzun bekleme
                                continue
                            return unique_products

                        html = await response.text()

                        # Daha uzun gecikme: 5-15 saniye
                        await asyncio.sleep(random.uniform(5, 15))
                        break  # Başarılıysa döngüden çık
            except Exception as e:
                print(f"🌐 İstek hatası: {e} (Deneme {attempt + 1}/3)")
                if attempt < 2:
                    await asyncio.sleep(random.uniform(5, 10))
                continue
        else:
            print(f"❌ {url} için maksimum deneme sayısına ulaşıldı.")
            return unique_products

        soup = BeautifulSoup(html, "html.parser")
        product_containers = soup.find_all(class_="product-thumb")

        for container in product_containers:
            try:
                name_tag = container.find(class_="name")
                product = name_tag.get_text(strip=True) if name_tag else "Ürün adı yok"

                price_container = container.find(class_="price")
                if price_container:
                    price_new = price_container.find(class_="price-new")
                    if price_new:
                        price = price_new.get_text(strip=True)
                    else:
                        price = price_container.get_text(strip=True)
                else:
                    price = "Fiyat yok"

                stock_status = "In Stock"
                if container.find(class_="label-outofstock"):
                    stock_status = "Out of Stock"

                unique_products.add(f"{product} = {price} |{stock_status}|")
                print(f"{product} = {price} |{stock_status}|")

            except Exception as e:
                print(f"⚠️ Ürün okunurken hata: {e}")

        return unique_products