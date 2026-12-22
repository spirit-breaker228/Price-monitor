import asyncio
from sqlalchemy import text
from app.database.engine import engine


async def main():
    try:
        async with engine.connect() as connection:
            result = await connection.execute(
                text("SELECT version()")
            )
            print(result.scalar_one())
            print("PostgreSQL connection successful!")
    except Exception as e:
        print(f"Connection error: {e}")
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())