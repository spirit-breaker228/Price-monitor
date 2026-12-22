from datetime import datetime, timezone

from sqlalchemy import select, update 
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import selectinload
from app.database.engine import SessionLocal
from app.database.models import Users, Products, Watchlist, PriceHistory
from app.scraper.scrape import scrape_one_product_info

"""Registration user"""

async def registr_user(chat_id: str) -> None:
    async with SessionLocal() as session:
        stmt = select(Users).where(Users.chat_id == chat_id)
        user_object = await session.execute(stmt)
        user = user_object.scalar_one_or_none()

        if user:
            return
        else:
            session.add(Users(chat_id=chat_id))
            await session.commit()

async def check_status(chat_id: str) -> bool:
    async with SessionLocal() as session:
        stmt = select(Users.is_subscribe).where(Users.chat_id == chat_id)
        user_object = await session.execute(stmt)
        user = user_object.scalar_one_or_none()
        return user
    
async def change_status(chat_id: str, status: bool) -> None:
    async with SessionLocal() as session:
        stmt = update(Users).where(Users.chat_id==chat_id).values(is_subscribe =status)
        await session.execute(stmt)
        await session.commit()

"""URL SEARCH / ADD"""


async def get_product_by_url(url):
    async with SessionLocal() as session:
        stmt = select(Products).where(Products.url == url)
        product = await session.execute(stmt)
        result = product.scalar_one_or_none() 
        return result
    
async def create_product(url):
    async with SessionLocal() as session:
        product_info = await scrape_one_product_info(url)
        if product_info is None:
            return None
        parsed_at = datetime.now(timezone.utc)
        product = Products(
            url=url,
            title=product_info.title,
            price=product_info.price,
            in_available=product_info.in_available
            )
        session.add(product)
        await session.flush()
        session.add(PriceHistory(
            product_id=product.id,
            price=product.price,
            timestamp=parsed_at,
        ))
        await session.commit()
        await session.refresh(product)
        return product

async def create_relationship(telegram_user_id, product_id):
    async with SessionLocal() as session:
        stmt = select(Users.id).where(Users.chat_id == telegram_user_id) 
        try:   
            result = await session.execute(stmt)
            user_id = result.scalar_one_or_none()
            if user_id is None:
                return
            watchlist = Watchlist(
                user_id = user_id,
                product_id = product_id
            )
            session.add(watchlist)
            await session.commit()
            await session.refresh(watchlist)
            return watchlist
        except Exception as e:
            await session.rollback()
            raise e

async def get_user_watchlist(telegram_user_id):
    async with SessionLocal() as session:
        stmt = (
            select(Watchlist)
            .join(Users)
            .options(selectinload(Watchlist.product))
            .where(Users.chat_id == telegram_user_id)
        )
        result = await session.execute(stmt)
        products_object_list = result.scalars().all()
        products_list = [item.product for item in products_object_list]
        return products_list

async def get_product_price_history(product_id: int):
    async with SessionLocal() as session:
        stmt = (
            select(PriceHistory)
            .join(Products)
            .options(selectinload(PriceHistory.product))
            .where(Products.id == product_id)
            .order_by(PriceHistory.timestamp.desc())
            .limit(2)
        )
        result = await session.execute(stmt)
        price_history = result.scalars().all()
        price_history_list = [
            {
                "price": item.price,
                "timestamp": item.timestamp,
                "title": item.product.title,
                "url": item.product.url
            }
            for item in price_history
        ]
        return price_history_list
    
async def delete_product_from_watchlist(telegram_user_id, product_id):
    async with SessionLocal() as session:
        stmt = select(Users.id).where(Users.chat_id == telegram_user_id)
        result = await session.execute(stmt)
        user_id = result.scalar_one_or_none()
        if user_id is None:
            return None
        stmt = select(Watchlist).where(Watchlist.user_id == user_id, Watchlist.product_id == product_id)
        result = await session.execute(stmt)
        watchlist_entry = result.scalar_one_or_none()
        if watchlist_entry is None:
            return None
        await session.delete(watchlist_entry)
        await session.commit()
        return watchlist_entry

"""APS SHEDULER"""
async def get_urls_for_scheduler():
    async with SessionLocal() as session:
        stmt = select(Products).join(Watchlist).join(Users).where(Users.is_subscribe == True).distinct()
        result = await session.execute(stmt)
        rows = result.scalars().all()
        return rows
async def update_products(old_products, new_products):
    if not old_products or not new_products:
        return

    values = [
        {
            "id": old_p.id,
            "title": new_p.title,
            "price": new_p.price,
            "in_available": new_p.in_available,
        }
        for old_p, new_p in zip(old_products, new_products)
        if new_p is not None and (
            old_p.title != new_p.title
            or old_p.price != new_p.price
            or old_p.in_available != new_p.in_available
        )
    ]

    if values:
        async with SessionLocal() as session:
            await session.execute(update(Products), values)
            await session.commit()

async def get_price(old_products):
    async with SessionLocal() as session:
        if old_products is None:
            return
        stmt = select(PriceHistory).join(Products).where(Products.id == old_products.id).order_by(PriceHistory.timestamp.desc())
        result = await session.execute(stmt)
        price_history = result.scalars().all()
        price_history_list = [
                    {
                        "price": item.price,
                        "timestamp": item.timestamp,
                        "title": item.product.title,
                        "url": item.product.url
                    }
                    for item in price_history
                ]
        return price_history_list

# async def save_products(scraped_products: list, db_products: list):
#     if not scraped_products or not db_products:
#         return

#     values = 
#     if not values:
#         return

#     async with SessionLocal() as session:
#         await session.execute(update(Products), values)
#         await session.commit()


# async def run_parser(urls):
#     logger.info(f'Urls: {urls}')
#     products = await scrape_multiple_product_info(urls)
#     logger.info(f"Products: {products}")
#     await save_products(products)
#     logger.info("Done")
# if __name__ == "__main__":
#     import asyncio
#     from pprint import pprint  # для гарного виводу списків/кортежів

#     async def main():
#         data = await get_urls_for_scheduler()
#         print(f"Знайдено записів: {len(data)}")
#         pprint(data)

#     asyncio.run(main())