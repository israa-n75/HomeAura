from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Address


class AddressSerializer(serializers.ModelSerializer):

    class Meta:
        model = Address
        fields = '__all__'
        read_only_fields = ['user']

    def validate_full_name(self, value):
        value = value.strip()

        if not value:
            raise serializers.ValidationError(
                "Full name cannot be empty."
            )

        return value

    def validate_phone(self, value):
        value = value.strip()

        if not value.isdigit() or len(value) != 10:
            raise serializers.ValidationError(
                "Enter a valid 10-digit phone number."
            )

        return value

    def validate_pincode(self, value):
        value = value.strip()

        if not value.isdigit() or len(value) != 6:
            raise serializers.ValidationError(
                "Enter a valid 6-digit pincode."
            )

        return value

    def validate(self, data):

        user = self.context['request'].user

        is_default = data.get(
            'is_default',
            getattr(self.instance, 'is_default', False)
        )

        if is_default:
            existing_default = Address.objects.filter(
                user=user,
                is_default=True
            )

            if self.instance:
                existing_default = existing_default.exclude(
                    pk=self.instance.pk
                )

            if existing_default.exists():
                raise serializers.ValidationError({
                    'is_default': 'You already have a default address.'
                })

        return data


class RegisterSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True,
        min_length=8
    )

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password']

    def validate_username(self, value):
        value = value.strip()

        if not value:
            raise serializers.ValidationError(
                "Username cannot be empty."
            )

        return value

    def create(self, validated_data):
        return User.objects.create_user(
            username=validated_data['username'],
            email=validated_data.get('email', ''),
            password=validated_data['password']
        )