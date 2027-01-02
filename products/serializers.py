from rest_framework import serializers
from .models import Category, Product, Tag


class CategorySerializer(serializers.ModelSerializer):

    class Meta:
        model = Category
        fields = '__all__'

    def validate_name(self, value):
        value = value.strip()

        if not value:
            raise serializers.ValidationError(
                "Category name cannot be empty."
            )

        return value


class TagSerializer(serializers.ModelSerializer):

    class Meta:
        model = Tag
        fields = '__all__'

    def validate_name(self, value):
        value = value.strip()

        if not value:
            raise serializers.ValidationError(
                "Tag name cannot be empty."
            )

        return value


class ProductSerializer(serializers.ModelSerializer):

    class Meta:
        model = Product
        fields = '__all__'

    def validate_name(self, value):
        value = value.strip()

        if not value:
            raise serializers.ValidationError(
                "Product name cannot be empty."
            )

        return value

    def validate_price(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "Product price must be greater than zero."
            )

        return value

    def validate_stock(self, value):
        if value < 0:
            raise serializers.ValidationError(
                "Stock cannot be negative."
            )

        return value

    def validate(self, data):

        category = data.get(
            'category',
            getattr(self.instance, 'category', None)
        )

        name = data.get(
            'name',
            getattr(self.instance, 'name', None)
        )

        if category and name:
            existing_product = Product.objects.filter(
                category=category,
                name__iexact=name
            )

            if self.instance:
                existing_product = existing_product.exclude(
                    pk=self.instance.pk
                )

            if existing_product.exists():
                raise serializers.ValidationError({
                    "name": "This product already exists in this category."
                })

        return data