import requests
from django.conf import settings
import urllib3

# Отключаем предупреждения о небезопасном запросе (из-за сертификатов Минцифры)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


def send_max_order_notification(order):
    """Отправка уведомления о новом заказе в MAX"""
    
    if not settings.MAX_BOT_TOKEN or not settings.MAX_CHAT_ID:
        print("❌ MAX не настроен (нет токена или chat_id)")
        return False

    # Собираем позиции заказа
    items_text = ""
    for item in order.items.all():
        items_text += f"• {item.name} × {item.quantity} — {item.total} ₽\n"

    # Определяем способ получения
    method_text = "🏃 Самовывоз" if order.delivery_method == 'pickup' else "🚚 Доставка"

    # Формируем текст сообщения
    message_text = f"""🆕 *НОВЫЙ ЗАКАЗ #{order.id}*

📦 *Способ:* {method_text}
👤 *Клиент:* {order.client_name}
📞 *Телефон:* {order.client_phone}
📍 *Адрес:* {order.address}
🕐 *Время:* {order.delivery_time}
💳 *Оплата:* {order.get_payment_method_display()}

📋 *Состав заказа:*
{items_text}

💰 *Сумма:* {order.total_amount} ₽
"""

    # ⭐ ВАЖНО: chat_id передаем в URL (query parameter), а не в теле
    url = f"https://platform-api2.max.ru/messages?chat_id={settings.MAX_CHAT_ID}"
    
    headers = {
        "Authorization": settings.MAX_BOT_TOKEN,
        "Content-Type": "application/json"
    }
    
    # В теле оставляем только текст сообщения
    data = {
        "text": message_text
    }

    try:
        # ⚠️ verify=False нужен из-за сертификатов Минцифры на Windows
        response = requests.post(url, headers=headers, json=data, timeout=10, verify=False)
        
        if response.status_code == 200:
            print("✅ MAX уведомление отправлено")
            return True
        else:
            print(f"❌ Ошибка MAX: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ Ошибка при отправке в MAX: {e}")
        return False