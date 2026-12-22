from app.database.engine import Base
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy import Numeric, String, Integer, ForeignKey, DateTime, UniqueConstraint
from datetime import datetime
from decimal import Decimal


class Users(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    chat_id: Mapped[int] = mapped_column(Integer, unique=True, index=True, nullable = False)
    is_subscribe: Mapped[bool] = mapped_column(default=False)
    watchlist: Mapped[list[Watchlist]] = relationship(back_populates="user")

class Products(Base):
    __tablename__ = "products"
    id: Mapped[int] = mapped_column(Integer, primary_key = True, index = True)
    url: Mapped[str] = mapped_column(String, nullable=False)
    price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable = False)
    title: Mapped[str] = mapped_column(String, unique=True, index=True,  nullable=False)
    in_available: Mapped[bool] = mapped_column(nullable=False)
    watchlist: Mapped[list[Watchlist]] = relationship(back_populates="product")
    price_history: Mapped[list[PriceHistory]] = relationship(back_populates="product")
    
class Watchlist(Base):
    __tablename__ = "watchlist"
    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "product_id",
            name="uq_watchlist_user_product"
        ),
    )
    id: Mapped[int] = mapped_column(Integer, primary_key = True, index = True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"))
    product_id: Mapped[int] = mapped_column(Integer, ForeignKey("products.id", ondelete="CASCADE"))
    user:Mapped[Users] = relationship(back_populates = "watchlist")
    product: Mapped[Products] = relationship(back_populates = "watchlist")
    
class PriceHistory(Base):
    __tablename__ = "price_histories"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    product_id: Mapped[int] = mapped_column(Integer, ForeignKey("products.id", ondelete="CASCADE"))
    price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    product: Mapped[Products] = relationship(back_populates="price_history")