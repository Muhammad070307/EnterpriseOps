from django.contrib import admin

from .models import InventoryItem


@admin.register(InventoryItem)
class InventoryItemAdmin(admin.ModelAdmin):
    list_display = (
        "item_code",
        "name",
        "category",
        "quantity",
        "minimum_stock_level",
        "stock_status",
        "is_active",
    )

    list_filter = (
        "category",
        "stock_status",
        "is_active",
    )

    search_fields = (
        "item_code",
        "name",
        "category",
        "supplier",
        "storage_location",
    )