
from decimal import Decimal

from django.db import transaction
from django.shortcuts import get_object_or_404

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

from .models import Order, OrderItem
from .serializers import OrderSerializer

from cart.models import Cart
from accounts.models import Address
from products.models import Product


class OrderListCreateAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):
        orders = Order.objects.filter(
            user=request.user
        ).prefetch_related('items', 'items__product')

        serializer = OrderSerializer(orders, many=True)
        return Response(serializer.data)

    @transaction.atomic
    def post(self, request):

        address_id = request.data.get('address')

        if not address_id:
            return Response(
                {"error": "Address ID is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        address = get_object_or_404(
            Address,
            pk=address_id,
            user=request.user
        )

        cart = get_object_or_404(
            Cart.objects.select_for_update(),
            user=request.user
        )

        cart_items = list(
            cart.items.select_related('product')
        )

        if not cart_items:
            return Response(
                {"error": "Your cart is empty"},
                status=status.HTTP_400_BAD_REQUEST
            )

        total_amount = Decimal('0.00')
        order_items_data = []

        for cart_item in cart_items:

            product = get_object_or_404(
                Product.objects.select_for_update(),
                pk=cart_item.product_id,
                is_active=True
            )

            if cart_item.quantity > product.stock:
                return Response(
                    {
                        "error": f"Insufficient stock for {product.name}"
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

            item_price = product.price
            subtotal = item_price * cart_item.quantity

            total_amount += subtotal

            order_items_data.append({
                'product': product,
                'quantity': cart_item.quantity,
                'price': item_price
            })

        order = Order.objects.create(
            user=request.user,
            address=address,
            total_amount=total_amount
        )

        for item in order_items_data:

            OrderItem.objects.create(
                order=order,
                product=item['product'],
                quantity=item['quantity'],
                price=item['price']
            )

            item['product'].stock -= item['quantity']
            item['product'].save(update_fields=['stock'])

        cart.items.all().delete()

        serializer = OrderSerializer(order)

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED
        )


class OrderDetailAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def get_object(self, pk, user):

        orders = Order.objects.prefetch_related(
            'items',
            'items__product'
        )

        if user.is_staff:
            return get_object_or_404(orders, pk=pk)

        return get_object_or_404(
            orders,
            pk=pk,
            user=user
        )

    def get(self, request, pk):

        order = self.get_object(pk, request.user)

        serializer = OrderSerializer(order)
        return Response(serializer.data)

    @transaction.atomic
    def patch(self, request, pk):

        if request.user.is_staff:
            order = get_object_or_404(
                Order.objects.select_for_update(),
                pk=pk
            )
        else:
            order = get_object_or_404(
                Order.objects.select_for_update(),
                pk=pk,
                user=request.user
            )

        new_status = request.data.get('status')

        if not new_status:
            return Response(
                {"error": "Status is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Customers can cancel pending orders only.
        if not request.user.is_staff:

            if order.status != 'pending' or new_status != 'cancelled':
                return Response(
                    {
                        "error": "Customers can only cancel pending orders."
                    },
                    status=status.HTTP_403_FORBIDDEN
                )

        allowed_transitions = {
            'pending': ['confirmed', 'cancelled'],
            'confirmed': ['shipped', 'cancelled'],
            'shipped': ['delivered'],
            'delivered': [],
            'cancelled': []
        }

        if new_status not in allowed_transitions.get(
            order.status, []
        ):
            return Response(
                {
                    "error": (
                        f"Cannot change order status "
                        f"from {order.status} to {new_status}."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        if new_status == 'cancelled':

            order_items = order.items.select_related('product')

            for item in order_items:

                product = Product.objects.select_for_update().get(
                    pk=item.product_id
                )

                product.stock += item.quantity
                product.save(update_fields=['stock'])

        order.status = new_status
        order.save(update_fields=['status'])

        serializer = OrderSerializer(order)
        return Response(serializer.data)
