from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
import aiohttp

import database as db
from config import CRYPTOBOT_TOKEN, SEND_TOKEN

router = Router()


@router.callback_query(F.data.startswith("pay_crypto_"))
async def pay_with_cryptobot(callback: CallbackQuery):
    """Оплата через CryptoBot"""
    product_id = int(callback.data.split("_")[2])
    product = await db.get_product(product_id)
    
    if not product:
        await callback.answer("❌ Товар не найден", show_alert=True)
        return
    
    if not CRYPTOBOT_TOKEN:
        await callback.answer(
            "❌ CryptoBot не настроен. Обратитесь к администратору.",
            show_alert=True
        )
        return
    
    # Создание инвойса через CryptoBot API
    try:
        async with aiohttp.ClientSession() as session:
            url = "https://pay.crypt.bot/api/createInvoice"
            headers = {"Crypto-Pay-API-Token": CRYPTOBOT_TOKEN}
            data = {
                "amount": product['price'],
                "currency_type": "fiat",
                "fiat": "RUB",
                "description": f"Покупка: {product['name']}",
                "payload": f"{callback.from_user.id}:{product_id}"
            }
            
            async with session.post(url, headers=headers, json=data) as response:
                if response.status == 200:
                    result = await response.json()
                    if result.get("ok"):
                        invoice_url = result["result"]["pay_url"]
                        invoice_id = result["result"]["invoice_id"]
                        
                        # Создать заказ
                        await db.create_order(
                            callback.from_user.id,
                            product_id,
                            product['price'],
                            "CRYPTO",
                            invoice_id
                        )
                        
                        await callback.message.edit_text(
                            f"💳 <b>Оплата через CryptoBot</b>\n\n"
                            f"📦 Товар: {product['name']}\n"
                            f"💰 Сумма: {product['price']}₽\n\n"
                            f"Перейдите по ссылке для оплаты:\n"
                            f"{invoice_url}\n\n"
                            f"После оплаты товар будет доставлен автоматически."
                        )
                        await callback.answer()
                        return
        
        await callback.answer("❌ Ошибка создания платежа", show_alert=True)
    
    except Exception as e:
        print(f"CryptoBot error: {e}")
        await callback.answer("❌ Ошибка при создании платежа", show_alert=True)


@router.callback_query(F.data.startswith("pay_send_"))
async def pay_with_send(callback: CallbackQuery):
    """Оплата через Send"""
    product_id = int(callback.data.split("_")[2])
    product = await db.get_product(product_id)
    
    if not product:
        await callback.answer("❌ Товар не найден", show_alert=True)
        return
    
    if not SEND_TOKEN:
        await callback.answer(
            "❌ Send не настроен. Обратитесь к администратору.",
            show_alert=True
        )
        return
    
    # Здесь должна быть интеграция с @send
    # API документация: https://send.tg/api
    
    await callback.answer(
        "💸 Оплата через Send в разработке.\n"
        "Используйте CryptoBot.",
        show_alert=True
    )


# Webhook для обработки платежей от CryptoBot
async def process_cryptobot_webhook(data: dict):
    """Обработка webhook от CryptoBot"""
    if data.get("status") == "paid":
        invoice_id = data.get("invoice_id")
        payload = data.get("payload", "").split(":")
        
        if len(payload) == 2:
            user_id = int(payload[0])
            product_id = int(payload[1])
            
            # Получить доступную товарную позицию
            item = await db.get_available_item(product_id)
            
            if item:
                # Отметить как проданную
                await db.mark_item_sold(item['id'])
                
                # Обновить статус заказа
                # (нужно найти заказ по invoice_id)
                
                # Отправить товар пользователю
                # (здесь нужен bot instance для отправки сообщения)
                
                return True
    
    return False
