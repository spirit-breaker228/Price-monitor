from aiogram import Bot, Dispatcher
import logging
import asyncio
from app.config import BOT_TOKEN
from app.bot.handlears import router1
async def main():
    logging.basicConfig(level= logging.INFO, format='%(asctime)s %(levelname)s: %(message)s')
    bot = Bot(BOT_TOKEN)
    dp = Dispatcher()
    dp.include_router(router1)
    await bot.delete_webhook(drop_pending_updates = True)
    await dp.start_polling(bot)
    
if __name__ == "__main__":
    asyncio.run(main())