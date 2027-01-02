
from rest_framework import serializers
from .models import Cart, CartItem


class CartItemSerializer(serializers.ModelSerializer):

    product_name = serializers.CharField(
        source='product.name',
        read_only=True
    )

    product_price = serializers.DecimalField(
        source='product.price',
        max_digits=10,
        decimal_places=2,
        read_only=True
    )

    class Meta:
        model = CartItem
        fields = [
            'id',
            'product',
            'product_name',
            'product_price',
            'quantity'
        ]

    def validate_product(self, value):

        if not value.is_active:
            raise serializers.ValidationError(
                "This product is not available."
            )

        return value

    def validate_quantity(self, value):

        if value < 1:
            raise serializers.ValidationError(
                "Quantity must be at least 1."
            )

        return value

    def validate(self, data):

        if self.instance:
            product = data.get('product', self.instance.product)
            quantity = data.get('quantity', self.instance.quantity)
        else:
            product = data.get('product')
            quantity = data.get('quantity', 1)

        if product:
            if not product.is_active:
                raise serializers.ValidationError({
                    'product': 'This product is not available.'
                })

            if quantity > product.stock:
                raise serializers.ValidationError({
                    'quantity': 'Requested quantity exceeds available stock.'
                })

        return data


class CartSerializer(serializers.ModelSerializer):

    items = CartItemSerializer(many=True, read_only=True)

    class Meta:
        model = Cart
        fields = [
            'id',
            'user',
            'created_at',
            'items'
        ]

        read_only_fields = ['user']
