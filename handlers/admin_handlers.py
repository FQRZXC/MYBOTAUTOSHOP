from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.filters import StateFilter

import database as db
import keyboards as kb

router = Router()


class AddCategory(StatesGroup):
    name = State()
    description = State()


class AddProduct(StatesGroup):
    category = State()
    name = State()
    description = State()
    price = State()


class EditProduct(StatesGroup):
    product_id = State()
    field = State()
    value = State()


class AddItems(StatesGroup):
    product_id = State()
    items = State()


async def check_admin(user_id: int) -> bool:
    """Проверка прав администратора"""
    return await db.is_admin(user_id)


@router.message(F.text == "👨‍💼 Админ-панель")
async def admin_panel(message: Message):
    """Админ-панель"""
    if not await check_admin(message.from_user.id):
        await message.answer("❌ У вас нет доступа к админ-панели.")
        return
    
    await message.answer(
        "👨‍💼 <b>Админ-панель</b>\n\n"
        "Выберите раздел:",
        reply_markup=kb.admin_menu_keyboard()
    )


@router.callback_query(F.data == "admin_menu")
async def admin_menu_callback(callback: CallbackQuery):
    """Админ меню (callback)"""
    if not await check_admin(callback.from_user.id):
        await callback.answer("❌ Нет доступа", show_alert=True)
        return
    
    await callback.message.edit_text(
        "👨‍💼 <b>Админ-панель</b>\n\n"
        "Выберите раздел:",
        reply_markup=kb.admin_menu_keyboard()
    )
    await callback.answer()


@router.callback_query(F.data == "admin_dashboard")
async def admin_dashboard(callback: CallbackQuery):
    """Dashboard со статистикой"""
    if not await check_admin(callback.from_user.id):
        await callback.answer("❌ Нет доступа", show_alert=True)
        return
    
    stats = await db.get_stats()
    
    text = (
        "📊 <b>Dashboard</b>\n\n"
        f"👥 Пользователей: <b>{stats['users']}</b>\n"
        f"📦 Товаров: <b>{stats['products']}</b>\n"
        f"🛒 Заказов: <b>{stats['orders']}</b>\n"
        f"💰 Продаж на сумму: <b>{stats['sales']:.2f}₽</b>"
    )
    
    await callback.message.edit_text(
        text,
        reply_markup=kb.admin_menu_keyboard()
    )
    await callback.answer()


@router.callback_query(F.data == "admin_categories")
async def admin_categories(callback: CallbackQuery):
    """Управление категориями"""
    if not await check_admin(callback.from_user.id):
        await callback.answer("❌ Нет доступа", show_alert=True)
        return
    
    categories = await db.get_categories()
    
    await callback.message.edit_text(
        "📁 <b>Управление категориями</b>",
        reply_markup=kb.admin_categories_keyboard(categories)
    )
    await callback.answer()


@router.callback_query(F.data == "add_category")
async def add_category_start(callback: CallbackQuery, state: FSMContext):
    """Начать добавление категории"""
    if not await check_admin(callback.from_user.id):
        await callback.answer("❌ Нет доступа", show_alert=True)
        return
    
    await callback.message.edit_text("📝 Введите название категории:")
    await state.set_state(AddCategory.name)
    await callback.answer()


@router.message(AddCategory.name)
async def add_category_name(message: Message, state: FSMContext):
    """Получить название категории"""
    await state.update_data(name=message.text)
    await message.answer("📝 Введите описание категории:")
    await state.set_state(AddCategory.description)


@router.message(AddCategory.description)
async def add_category_description(message: Message, state: FSMContext):
    """Создать категорию"""
    data = await state.get_data()
    
    await db.add_category(data['name'], message.text)
    await message.answer("✅ Категория успешно добавлена!")
    
    await state.clear()
    
    categories = await db.get_categories()
    await message.answer(
        "📁 <b>Управление категориями</b>",
        reply_markup=kb.admin_categories_keyboard(categories)
    )


@router.callback_query(F.data == "admin_products")
async def admin_products(callback: CallbackQuery):
    """Управление товарами"""
    if not await check_admin(callback.from_user.id):
        await callback.answer("❌ Нет доступа", show_alert=True)
        return
    
    categories = await db.get_categories()
    all_products = []
    
    for category in categories:
        products = await db.get_products_by_category(category['id'])
        all_products.extend(products)
    
    await callback.message.edit_text(
        "📦 <b>Управление товарами</b>",
        reply_markup=kb.admin_products_keyboard(all_products)
    )
    await callback.answer()


@router.callback_query(F.data == "add_product")
async def add_product_start(callback: CallbackQuery, state: FSMContext):
    """Начать добавление товара"""
    if not await check_admin(callback.from_user.id):
        await callback.answer("❌ Нет доступа", show_alert=True)
        return
    
    categories = await db.get_categories()
    
    if not categories:
        await callback.answer("❌ Сначала создайте категорию!", show_alert=True)
        return
    
    text = "📁 Выберите категорию для товара:\n\n"
    for cat in categories:
        text += f"{cat['id']}. {cat['name']}\n"
    text += "\nВведите номер категории:"
    
    await callback.message.edit_text(text)
    await state.set_state(AddProduct.category)
    await callback.answer()


@router.message(AddProduct.category)
async def add_product_category(message: Message, state: FSMContext):
    """Получить категорию товара"""
    try:
        category_id = int(message.text)
        await state.update_data(category_id=category_id)
        await message.answer("📝 Введите название товара:")
        await state.set_state(AddProduct.name)
    except ValueError:
        await message.answer("❌ Введите корректный номер категории!")


@router.message(AddProduct.name)
async def add_product_name(message: Message, state: FSMContext):
    """Получить название товара"""
    await state.update_data(name=message.text)
    await message.answer("📝 Введите описание товара:")
    await state.set_state(AddProduct.description)


@router.message(AddProduct.description)
async def add_product_description(message: Message, state: FSMContext):
    """Получить описание товара"""
    await state.update_data(description=message.text)
    await message.answer("💰 Введите цену товара (в рублях):")
    await state.set_state(AddProduct.price)


@router.message(AddProduct.price)
async def add_product_price(message: Message, state: FSMContext):
    """Создать товар"""
    try:
        price = float(message.text)
        data = await state.get_data()
        
        await db.add_product(
            data['category_id'],
            data['name'],
            data['description'],
            price
        )
        
        await message.answer("✅ Товар успешно добавлен!")
        await state.clear()
        
        categories = await db.get_categories()
        all_products = []
        
        for category in categories:
            products = await db.get_products_by_category(category['id'])
            all_products.extend(products)
        
        await message.answer(
            "📦 <b>Управление товарами</b>",
            reply_markup=kb.admin_products_keyboard(all_products)
        )
    except ValueError:
        await message.answer("❌ Введите корректную цену!")


@router.callback_query(F.data.startswith("edit_product_"))
async def edit_product_menu(callback: CallbackQuery):
    """Меню редактирования товара"""
    if not await check_admin(callback.from_user.id):
        await callback.answer("❌ Нет доступа", show_alert=True)
        return
    
    product_id = int(callback.data.split("_")[2])
    product = await db.get_product(product_id)
    
    if not product:
        await callback.answer("❌ Товар не найден", show_alert=True)
        return
    
    text = (
        f"✏️ <b>Редактирование товара</b>\n\n"
        f"📦 Название: {product['name']}\n"
        f"📝 Описание: {product['description']}\n"
        f"💰 Цена: {product['price']}₽\n"
        f"📊 В наличии: {product['stock']} шт."
    )
    
    await callback.message.edit_text(
        text,
        reply_markup=kb.edit_product_keyboard(product_id)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("add_items_"))
async def add_items_start(callback: CallbackQuery, state: FSMContext):
    """Начать добавление товарных позиций"""
    if not await check_admin(callback.from_user.id):
        await callback.answer("❌ Нет доступа", show_alert=True)
        return
    
    product_id = int(callback.data.split("_")[2])
    
    await state.update_data(product_id=product_id)
    await callback.message.edit_text(
        "📦 Отправьте товарные позиции (каждая с новой строки):\n\n"
        "Например:\n"
        "ключ1:значение1\n"
        "ключ2:значение2\n"
        "ключ3:значение3"
    )
    await state.set_state(AddItems.items)
    await callback.answer()


@router.message(AddItems.items)
async def add_items_process(message: Message, state: FSMContext):
    """Добавить товарные позиции"""
    data = await state.get_data()
    product_id = data['product_id']
    
    items = message.text.strip().split('\n')
    count = 0
    
    for item in items:
        if item.strip():
            await db.add_product_item(product_id, item.strip())
            count += 1
    
    # Обновить количество товара
    await db.update_product(product_id, stock=count)
    
    await message.answer(f"✅ Добавлено {count} товарных позиций!")
    await state.clear()


@router.callback_query(F.data.startswith("delete_product_"))
async def delete_product_confirm(callback: CallbackQuery):
    """Подтверждение удаления товара"""
    if not await check_admin(callback.from_user.id):
        await callback.answer("❌ Нет доступа", show_alert=True)
        return
    
    product_id = int(callback.data.split("_")[2])
    
    await callback.message.edit_text(
        "⚠️ Вы уверены, что хотите удалить этот товар?",
        reply_markup=kb.confirm_keyboard("delete_product", product_id)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("confirm_delete_product_"))
async def delete_product_confirmed(callback: CallbackQuery):
    """Удалить товар"""
    if not await check_admin(callback.from_user.id):
        await callback.answer("❌ Нет доступа", show_alert=True)
        return
    
    product_id = int(callback.data.split("_")[3])
    await db.delete_product(product_id)
    
    await callback.answer("✅ Товар удален!", show_alert=True)
    
    categories = await db.get_categories()
    all_products = []
    
    for category in categories:
        products = await db.get_products_by_category(category['id'])
        all_products.extend(products)
    
    await callback.message.edit_text(
        "📦 <b>Управление товарами</b>",
        reply_markup=kb.admin_products_keyboard(all_products)
    )


@router.callback_query(F.data == "admin_users")
async def admin_users(callback: CallbackQuery):
    """Управление пользователями"""
    if not await check_admin(callback.from_user.id):
        await callback.answer("❌ Нет доступа", show_alert=True)
        return
    
    stats = await db.get_stats()
    
    await callback.message.edit_text(
        f"👥 <b>Пользователи</b>\n\n"
        f"Всего пользователей: {stats['users']}\n\n"
        "Функционал в разработке...",
        reply_markup=kb.admin_menu_keyboard()
    )
    await callback.answer()
