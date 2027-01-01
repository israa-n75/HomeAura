from django.contrib import admin
from .models import Address

@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'full_name',
        'phone',
        'city',
        'user',
        'is_default'
    )
    list_filter = ('city', 'is_default')
    search_fields = ('full_name', 'phone', 'city')
