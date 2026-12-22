from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart
from app.bot.keyboadrs import checklist_button, get_main_keyboard, get_subscribe_keyboard, get_unsubscribe_keyboard, Product_keyborad, get_product_keyboard, delete_relationship_keyboard
from app.database.crud import delete_product_from_watchlist, registr_user, check_status, change_status, get_product_by_url, create_product, create_relationship, get_user_watchlist, get_product_price_history
router1 = Router()

@router1.message(CommandStart())
async def start_message(message:Message):
    await registr_user(message.from_user.id)
    welcome_text = (
            "👋 Hello! Welcome to **Price Monitor Bot** — your personal assistant for tracking prices and finding the best deals! 🛒\n\n"
            "🔍 **What I can do:**\n"
            "• Save and analyze products via links (e.g., from Amazon).\n"
            "• Regularly check current prices in the background.\n"
            "• Notify you when the product price drops! 📉\n\n"
            "👉 **How to start?** "
        )
    await message.answer(welcome_text, reply_markup=get_main_keyboard(), parse_mode="HTML")

@router1.callback_query(F.data == "subscribe_status")
async def check_subscirbe_status(callback: CallbackQuery):
    status = await check_status(callback.from_user.id)
    text = f"📊 <b>Subscription Status</b>\n\n• <b>Status:</b> {'🟢 Active' if status else '🔴 Inactive'}"
    markup = get_subscribe_keyboard() if status else get_unsubscribe_keyboard()
    await callback.message.edit_text(text= text, reply_markup=markup)
    await callback.answer()

@router1.callback_query(F.data == "subscribe")
async def subscirbe_status(callback: CallbackQuery):
    await change_status(callback.from_user.id, status = True)
    await check_subscirbe_status(callback)
    await callback.answer()

@router1.callback_query(F.data == "unsubscribe")
async def unsubscirbe_status(callback: CallbackQuery):
    await change_status(callback.from_user.id, status = False)
    await check_subscirbe_status(callback)
    await callback.answer()

@router1.callback_query(F.data == "back")
async def back_to_menu(callback: CallbackQuery):
    welcome_text = (
            "👋 Hello! Welcome to **Price Monitor Bot** — your personal assistant for tracking prices and finding the best deals! 🛒\n\n"
            "🔍 **What I can do:**\n"
            "• Save and analyze products via links (e.g., from Amazon).\n"
            "• Regularly check current prices in the background.\n"
            "• Notify you when the product price drops! 📉\n\n"
            "👉 **How to start?** "
    )
    await callback.message.edit_text(welcome_text, reply_markup=get_main_keyboard(), parse_mode="HTML")
    await callback.answer()

@router1.message(F.text.startswith("http"))
async def get_url(message: Message):
    user_text = message.text
    product = await get_product_by_url(user_text)

    if product is None:
        product = await create_product(user_text)

    if product is None:
        await message.answer("Wrong URL")
        return

    product_id = product.id
    user_id = message.from_user.id
    await create_relationship(user_id, product_id)
    await message.answer(f"URL succsefull accepted")

@router1.callback_query(F.data == "back_to_cheklist")
@router1.callback_query(F.data == "check_products")
async def product_callback(callback: CallbackQuery):
    product_list = await get_user_watchlist(telegram_user_id=callback.from_user.id)
    if not product_list:
            await callback.message.edit_text("Your watchlist is empty.")
            await callback.answer()
            return
    murkup = get_product_keyboard(product_list)
    await callback.message.edit_text("Your watchlist:", reply_markup=murkup)
    await callback.answer()

@router1.callback_query(Product_keyborad.filter(F.action == "view"))
async def product_detail_callback(callback: CallbackQuery, callback_data: Product_keyborad):
    product_id = callback_data.product_id
    price_history = await get_product_price_history(product_id)
    if not price_history:
        await callback.message.edit_text("No price history available for this product.")
        await callback.answer()
        return
    text = (
        f"🛒 {price_history[0]['title']}\n\n"
        f"💰 Current price: {price_history[0]['price']}\n"
        f"📅 Last update: {price_history[0]['timestamp']}\n"
        f"📉 Previous price: "
        f"{price_history[1]['price'] if len(price_history) > 1 else 'No history'}\n"
        f"🔗 {price_history[0]['url']}"
)
    await callback.message.edit_text(f"Price history for product ID {product_id}:\n\n{text}", reply_markup=checklist_button())
    await callback.answer()

@router1.callback_query(F.data == "delete_product")
async def delete_product_callback(callback: CallbackQuery):
    product_list = await get_user_watchlist(telegram_user_id=callback.from_user.id)
    if not product_list:
        await callback.message.edit_text("Your watchlist is empty.")
        await callback.answer()
        return
    murkup = delete_relationship_keyboard(product_list)
    await callback.message.edit_text("Select a product to delete from your watchlist:", reply_markup=murkup)
    await callback.answer()

@router1.callback_query(Product_keyborad.filter(F.action == "delete"))
async def delete_product_detail_callback(callback: CallbackQuery, callback_data: Product_keyborad):
    product_id = callback_data.product_id
    user_id = callback.from_user.id
    watchlist_entry = await delete_product_from_watchlist(user_id, product_id)
    await callback.message.edit_text(f"Product with ID {product_id} has been removed from your watchlist." if watchlist_entry else "Failed to remove product from your watchlist.")
    await delete_product_callback(callback)
    await callback.answer()

