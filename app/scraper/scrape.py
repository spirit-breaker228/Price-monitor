import asyncio
import logging
import re
import lxml
from bs4 import BeautifulSoup
from curl_cffi import AsyncSession
from decimal  import Decimal
from pydantic import BaseModel, ValidationError, json
import random

logger = logging.getLogger(__name__)

class Product(BaseModel):
    title: str
    price: Decimal | None = None
    in_available: bool | None = None

async def fetch_page(url: str, session: AsyncSession):
    response = await session.get(url)
    response.raise_for_status()
    print("STATUS:", response.status_code)
    print("FINAL URL:", response.url)
    print("HTML LENGTH:", len(response.text))
    return response.text

def get_price_from_html(price_text: str) -> Decimal | None:
    pattern = r"(?:\$|EUR)\s?(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)"
    cleaned_price = re.search(pattern, price_text)

    if cleaned_price:
        return Decimal(cleaned_price.group(1).replace(",", ""))

    logger.warning("Price not found in text: %s", price_text)
    return None

def get_product_info_from_html(html: str):
    soup = BeautifulSoup(html, "lxml")

    # 1. Отримуємо назву товару
    title_tag = soup.select_one("#productTitle")
    if not title_tag:
        logger.warning("Product title not found.")
        return None
    title = title_tag.get_text(strip=True)

    price = None

    # 2. Шукаємо ціну через селектори .a-price .a-offscreen
    price_tags = soup.select(".a-price .a-offscreen")
    for tag in price_tags:
        parsed_price = get_price_from_html(tag.get_text(strip=True))
        if parsed_price is not None:
            price = parsed_price
            break
    if price is None:
        scripts = soup.find_all("script", type="application/ld+json")
        for script in scripts:
            try:
                data = json.loads(script.string or script.get_text())
                objects = data if isinstance(data, list) else [data]
                for obj in objects:
                    if not isinstance(obj, dict):
                        continue
                    offers = obj.get("offers", [])
                    if isinstance(offers, dict):
                        offers = [offers]
                    for offer in offers:
                        if not isinstance(offer, dict):
                            continue
                        raw_price = offer.get("price")
                        if raw_price is not None:
                            price = Decimal(str(raw_price))
                            break
                    if price is not None:
                        break
            except (json.JSONDecodeError, TypeError, ValueError):
                continue
            if price is not None:
                break
    in_available = price is not None

    if price is None:
        logger.warning(f"Price not found for product: {title}")
        return Product(title=title, price=None, in_available=False)
    try:
        return Product(
            title=title,
            price=price,
            in_available=in_available
        )
    except ValidationError as e:
        logger.error(f"Product validation error: {e}")
        return None
async def scrape_one_product_info(url: str):
    async with AsyncSession(impersonate="chrome124", timeout=15) as session:
        html = await fetch_page(url, session)
        return get_product_info_from_html(html)

    
async def scrape_multiple_product_info(urls: list[str]):
    results = []

    async with AsyncSession(
        impersonate="chrome124",
        timeout=15
    ) as session:

        for url in urls:
            try:
                html = await fetch_page(url, session)

                if "To discuss automated access" in html or "api-services-support@amazon.com" in html:
                    logger.warning(f"Amazon CAPTCHA / Bot block detected for URL: {url}")
                    results.append(None)
                    await asyncio.sleep(random.uniform(20.0, 35.0))
                    continue

                product = get_product_info_from_html(html)
                results.append(product)

            except Exception:
                logger.exception(f"Failed to scrape: {url}")
                results.append(None)

            sleep_time = random.uniform(7.0, 15.0)
            print(f"Sleeping for {sleep_time:.2f} seconds...")
            await asyncio.sleep(sleep_time)

    return results 












# def get_product_info_from_html(html: str):
#     soup = BeautifulSoup(html, "lxml")
#     title_tag = soup.find("span", {"id": "productTitle"})
#     price_tag = soup.select_one("#apex-pricetopay-accessibility-label")
#     if title_tag is None or price_tag is None:
#         logger.warning("Product title or price not found in HTML.")
#         return None
#     title = title_tag.get_text().strip()
#     price = get_price_from_html(price_tag.get_text())
#     available = True if price is not None else False
#     try:
#         product = Product(title=title, price=price, in_available=available)
#         return product
#     except ValidationError as e:
#         logger.error(f"Error creating product: {e}")
#         return None