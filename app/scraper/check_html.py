import logging
import re
import json
from decimal import Decimal
from curl_cffi import AsyncSession
from bs4 import BeautifulSoup

async def fetch_page(url: str, session: AsyncSession) -> str:
    # 1. Прогріваємо сесію на головній сторінці, якщо кук ще немає
    if not session.cookies:
        await session.get("https://www.amazon.com/")

    response = await session.get(url)
    response.raise_for_status()

    # 2. Якщо з'явилася заглушка "Continue shopping" (validateCaptcha)
    if "validateCaptcha" in response.text:
        soup = BeautifulSoup(response.text, "lxml")
        form = soup.find("form", {"action": "/errors_page/validateCaptcha"})
        
        if form:
            # Збираємо всі приховані поля (amzn, amzn-r, field-keywords)
            params = {
                inp["name"]: inp.get("value", "")
                for inp in form.find_all("input")
                if inp.get("name")
            }
            # Надсилаємо форму — Amazon запише куку підтвердження у session
            await session.get("https://amazon.com", params=params)
            
            # Повторюємо запит до цільової сторінки товару
            response = await session.get(url)
            response.raise_for_status()

    print("STATUS:", response.status_code)
    print("FINAL URL:", response.url)
    print("HTML LENGTH:", len(response.text))
    return response.text