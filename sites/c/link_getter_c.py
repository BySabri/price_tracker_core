import aiohttp
import asyncio
from bs4 import BeautifulSoup
import re
import random

class LinkGetter:
    @staticmethod
    async def scrape_unique_links(url):
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36",
            "Accept-Language": "en-US,en;q=0.9",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9",
            "Connection": "keep-alive"
        }

        unique_links = set()

        async with aiohttp.ClientSession(headers=headers) as session:

            # Menü linklerini çek
            async def get_menu_links():
                async with session.get(url) as response:
                    if response.status != 200:
                        print(f"❌ Ana sayfa yüklenemedi: {response.status}")
                        return []

                    html = await response.text()
                    soup = BeautifulSoup(html, "html.parser")
                    links = []
                    for link in soup.select(".super-menu a"):
                        href = link.get("href")
                        if href:
                            full_url = href if href.startswith("http") else url.rstrip("/") + "/" + href.lstrip("/")
                            links.append(full_url)
                    return links

            async def get_max_page(full_url):
                try:
                    async with session.get(full_url) as response:
                        if response.status != 200:
                            return 1
                        html = await response.text()
                        soup = BeautifulSoup(html, "html.parser")

                        results_div = soup.find("div", class_="results")
                        if results_div:
                            text = results_div.get_text(strip=True)
                            match = re.search(r"\((\d+)\s*Sayfa\)", text)
                            if match:
                                return int(match.group(1))
                        await asyncio.sleep(1)
                        return 1
                except Exception as e:
                    print(f"❌ Sayfa sayısı alınamadı: {e}")
                    return 1

            # Belirli bir menü için tüm sayfa linklerini ekle
            async def add_all_pages(menu_url, max_page):
                for i in range(1, max_page + 1):
                    page_url = f"{menu_url}?page={i}"
                    unique_links.add(page_url)
                    print(f"📄 Eklendi: {page_url}")

            # Menüleri gez, her biri için tüm sayfaları ekle
            menu_links = await get_menu_links()
            for menu_link in menu_links:
                print("🧭 Menü:", menu_link)
                max_page = await get_max_page(menu_link)
                print(f"🔢 Sayfa sayısı: {max_page}")
                await add_all_pages(menu_link, max_page)
                await asyncio.sleep(1)

        return list(unique_links)
