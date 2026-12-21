from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .serializers import OrderSerializer
from .notifications import send_max_order_notification


def index(request):
    """Главная страница с меню"""
    return render(request, 'bookings/index.html')


def cart(request):
    """Страница корзины"""
    return render(request, 'bookings/cart.html')


def checkout(request):
    """Страница оформления заказа"""
    return render(request, 'bookings/checkout.html')

def privacy(request):
    """Страница политики обработки персональных данных"""
    return render(request, 'bookings/privacy.html')


@csrf_exempt
@api_view(['POST'])
def create_order(request):
    """API для создания заказа на доставку/самовывоз"""

    print("=" * 50)
    print("📥 Получен запрос на создание заказа")
    print(f"📥 Данные: {request.data}")

    serializer = OrderSerializer(data=request.data)
    if serializer.is_valid():
        order = serializer.save()
        print(f"✅ Заказ #{order.id} создан")

        # Отправляем уведомление в MAX
        try:
            send_max_order_notification(order)
        except Exception as e:
            print(f"⚠️ Ошибка уведомления: {e}")

        return Response(
            {
                "message": f"Заказ #{order.id} успешно оформлен! Мы перезвоним вам для подтверждения.",
                "order": serializer.data
            },
            status=status.HTTP_201_CREATED
        )

    print(f"❌ Ошибка валидации: {serializer.errors}")
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)