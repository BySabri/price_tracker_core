import asyncio
import os
from sites.my.page_scraping_my import PageScraper
from sites.my.link_getter_my import LinkGetter
from scraping_utils.scraping_utils import ScrapingUtils
from scraping_utils.parse_and_save_to_mongodb import parse
from dotenv import load_dotenv

dotenv_path = os.path.join(os.path.dirname(__file__), '..', '.env')
load_dotenv(dotenv_path)

class SiteScraper:
    @staticmethod
    async def huge_scraper():
        base_url = os.getenv('MY_SITE_LINK')
        category_links = set(await LinkGetter.scrape_unique_links(base_url))
        unique_products = set()

        if category_links:
            await ScrapingUtils.process_category_links(
                category_links,
                base_url,
                unique_products,
                SiteScraper.scrape_category
            )

        parse(unique_products, os.getenv('MY_SITE_SHORT_LINK'))

    @staticmethod
    async def scrape_category(url, unique_products):
        try:
            products = await PageScraper.scraping(url)
            if products:
                for product in products:
                    unique_products.add(product)
        except Exception as e:
            print(f"⚠️ {url} adresine bağlanırken hata oluştu: {e}")

if __name__ == "__main__":
    asyncio.run(SiteScraper.huge_scraper())