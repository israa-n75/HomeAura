
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404

from .models import Cart, CartItem
from products.models import Product
from .serializers import CartSerializer, CartItemSerializer


class CartAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        cart, created = Cart.objects.get_or_create(
            user=request.user
        )

        cart = Cart.objects.prefetch_related(
            'items__product'
        ).get(pk=cart.pk)

        serializer = CartSerializer(cart)
        return Response(serializer.data)


class CartItemListCreateAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        cart, created = Cart.objects.get_or_create(
            user=request.user
        )

        serializer = CartItemSerializer(data=request.data)

        if serializer.is_valid():
            product = serializer.validated_data['product']
            quantity = serializer.validated_data['quantity']

            cart_item = CartItem.objects.filter(
                cart=cart,
                product=product
            ).first()

            if cart_item:
                new_quantity = cart_item.quantity + quantity

                if new_quantity > product.stock:
                    return Response(
                        {
                            "error": "Requested quantity exceeds available stock."
                        },
                        status=status.HTTP_400_BAD_REQUEST
                    )

                cart_item.quantity = new_quantity
                cart_item.save()

            else:
                cart_item = serializer.save(cart=cart)

            response_serializer = CartItemSerializer(cart_item)

            return Response(
                response_serializer.data,
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


class CartItemDetailAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get_object(self, pk, user):
        return get_object_or_404(
            CartItem.objects.select_related('product'),
            pk=pk,
            cart__user=user
        )

    def patch(self, request, pk):
        cart_item = self.get_object(pk, request.user)

        serializer = CartItemSerializer(
            cart_item,
            data=request.data,
            partial=True
        )

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    def delete(self, request, pk):
        cart_item = self.get_object(pk, request.user)
        cart_item.delete()

        return Response(
            {"message": "Cart item removed successfully"},
            status=status.HTTP_200_OK
        )

