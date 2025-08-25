import asyncio
from datetime import datetime
from sites.c.huge_scraping_c import SiteScraper as CScraper
from sites.e.huge_scraping_e import SiteScraper as EScraper
from sites.k.huge_scraping_k import SiteScraper as KScraper
from sites.my.huge_scraping_my import SiteScraper as MyScraper
# from sites.m.huge_scraping_m import SiteScraper as MScraper


def log(message):
    with open(r"scraper_log.txt", "a", encoding="utf-8") as f:
        f.write(f"{datetime.now().strftime('%d-%m-%Y , %H:%M')} - {message}\n")

async def main():
    log("Scraper başladı.")
    tasks = [
        CScraper.huge_scraper(),
        EScraper.huge_scraper(),
        KScraper.huge_scraper(),
        MyScraper.huge_scraper(),
        # MScraper.huge_scraper(),
    ]
    await asyncio.gather(*tasks)
    log("Scraper bitti.")

if __name__ == "__main__":
    asyncio.run(main())


