from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder 
from aiogram.filters.callback_data import CallbackData


def get_main_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Tracking products", callback_data="check_products")],
            [InlineKeyboardButton(text ="📩 Subscribe status", callback_data="subscribe_status")],
        ]
    )
def get_subscribe_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="❌ Unsubscribe", callback_data="unsubscribe")],
            [InlineKeyboardButton(text="🔙 Back to menu", callback_data="back")],
        ]
    )
def get_unsubscribe_keyboard():
        return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🔔 Subscribe", callback_data="subscribe")],
            [InlineKeyboardButton(text="🔙 Back to menu", callback_data="back")],
        ]
    )
class Product_keyborad(CallbackData, prefix="product"):
    product_id: int
    action: str 
     
def get_product_keyboard(product_list: list):
    builder = InlineKeyboardBuilder()
    for product in product_list:
        builder.button(text=product.title, callback_data=Product_keyborad(product_id=product.id, action="view").pack())
    builder.button(text="Delete from watchlist", callback_data="delete_product")
    builder.button(text="🔙 Back to menu", callback_data="back")
    builder.adjust(1, 1)
    return builder.as_markup()

def delete_relationship_keyboard(product_list: list):
    builder = InlineKeyboardBuilder()
    for product in product_list:
        builder.button(text=product.title, callback_data=Product_keyborad(product_id=product.id, action="delete").pack())
    builder.button(text="🔙 Back", callback_data="check_products")
    builder.adjust(1, 1)
    return builder.as_markup()

def checklist_button():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🔙 Back to menu", callback_data="back_to_cheklist")],
        ]
    )
