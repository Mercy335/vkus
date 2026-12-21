from rest_framework import serializers
from .models import Order, OrderItem


class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = ['name', 'quantity', 'price']


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True)
    
    class Meta:
        model = Order
        fields = [
            'id', 'client_name', 'client_phone', 'address',
            'delivery_time', 'payment_method', 'comment',
            'status', 'total_amount', 'delivery_cost',
            'created_at', 'items',
            'delivery_method',
        ]
        read_only_fields = ['status', 'total_amount', 'created_at']
    
    def create(self, validated_data):
        items_data = validated_data.pop('items')
        
        # Считаем сумму
        subtotal = sum(item['price'] * item['quantity'] for item in items_data)
        delivery_cost = validated_data.get('delivery_cost', 150)
        total = subtotal + delivery_cost
        
        # Создаем заказ
        order = Order.objects.create(
            total_amount=total,
            **validated_data
        )
        
        # Создаем позиции заказа
        for item_data in items_data:
            OrderItem.objects.create(order=order, **item_data)
        
        return order