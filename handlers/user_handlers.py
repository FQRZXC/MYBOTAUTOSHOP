from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

import database as db
import keyboards as kb

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message):
    """Обработчик команды /start"""
    user = message.from_user
    await db.add_user(user.id, user.username, user.first_name)
    
    is_admin = await db.is_admin(user.id)
    
    await message.answer(
        f"👋 Добро пожаловать, {user.first_name}!\n\n"
        "🛍 Это магазин автопродаж.\n"
        "Выберите раздел из меню ниже:",
        reply_markup=kb.main_menu_keyboard(is_admin)
    )


@router.message(F.text == "🛍 Каталог")
async def show_catalog(message: Message):
    """Показать каталог"""
    categories = await db.get_categories()
    
    if not categories:
        await message.answer("📭 Каталог пока пуст.")
        return
    
    await message.answer(
        "📁 Выберите категорию:",
        reply_markup=kb.categories_keyboard(categories)
    )


@router.callback_query(F.data == "back_to_categories")
async def back_to_categories(callback: CallbackQuery):
    """Вернуться к категориям"""
    categories = await db.get_categories()
    
    await callback.message.edit_text(
        "📁 Выберите категорию:",
        reply_markup=kb.categories_keyboard(categories)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("category_"))
async def show_category(callback: CallbackQuery):
    """Показать товары категории"""
    category_id = int(callback.data.split("_")[1])
    products = await db.get_products_by_category(category_id)
    
    if not products:
        await callback.answer("📭 В этой категории пока нет товаров.", show_alert=True)
        return
    
    await callback.message.edit_text(
        "📦 Выберите товар:",
        reply_markup=kb.products_keyboard(products, category_id)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("product_"))
async def show_product(callback: CallbackQuery):
    """Показать детали товара"""
    product_id = int(callback.data.split("_")[1])
    product = await db.get_product(product_id)
    
    if not product:
        await callback.answer("❌ Товар не найден.", show_alert=True)
        return
    
    text = (
        f"📦 <b>{product['name']}</b>\n\n"
        f"{product['description']}\n\n"
        f"💰 Цена: <b>{product['price']}₽</b>\n"
        f"📊 В наличии: <b>{product['stock']}</b> шт."
    )
    
    await callback.message.edit_text(
        text,
        reply_markup=kb.product_detail_keyboard(product_id, product['category_id'])
    )
    await callback.answer()


@router.callback_query(F.data.startswith("buy_"))
async def buy_product(callback: CallbackQuery):
    """Купить товар"""
    product_id = int(callback.data.split("_")[1])
    product = await db.get_product(product_id)
    
    if not product or product['stock'] <= 0:
        await callback.answer("❌ Товар закончился.", show_alert=True)
        return
    
    await callback.message.edit_text(
        f"💳 Выберите способ оплаты для товара:\n"
        f"<b>{product['name']}</b>\n\n"
        f"💰 Сумма: <b>{product['price']}₽</b>",
        reply_markup=kb.payment_method_keyboard(product_id)
    )
    await callback.answer()


@router.message(F.text == "📦 Мои покупки")
async def my_purchases(message: Message):
    """Показать покупки пользователя"""
    await message.answer(
        "📦 Ваши покупки:\n\n"
        "Здесь будет отображаться история ваших покупок."
    )


@router.message(F.text == "ℹ️ Информация")
async def info(message: Message):
    """Информация о боте"""
    await message.answer(
        "ℹ️ <b>Информация о магазине</b>\n\n"
        "🛍 Автоматический магазин цифровых товаров\n"
        "💳 Принимаем криптовалюту через CryptoBot и Send\n"
        "⚡️ Мгновенная доставка после оплаты\n\n"
        "📞 Поддержка: @support"
    )


@router.callback_query(F.data == "back_to_main")
async def back_to_main(callback: CallbackQuery):
    """Вернуться в главное меню"""
    is_admin = await db.is_admin(callback.from_user.id)
    
    await callback.message.delete()
    await callback.message.answer(
        "🏠 Главное меню",
        reply_markup=kb.main_menu_keyboard(is_admin)
    )
    await callback.answer()
