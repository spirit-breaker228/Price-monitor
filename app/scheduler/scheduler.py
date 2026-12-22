from aiogram import Bot
import asyncio
import logging

from curl_cffi import AsyncSession
from app.database.crud import get_urls_for_scheduler
from app.scraper.scrape import scrape_multiple_product_info


async def start_scheduler():
    products = await get_urls_for_scheduler()

    urls = [product.url for product in products]
    print("\nURLS FOR SCRAPING:", urls)
    data = await scrape_multiple_product_info(urls)

    print("\nFINAL RESULTS:")
    for url, product in zip(urls, data):
        print(url, "->", product)


if __name__ == "__main__":
    asyncio.run(start_scheduler())


    


