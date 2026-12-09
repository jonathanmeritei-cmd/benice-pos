from rest_framework import serializers
from .models import Category, Supplier, Product, StockMovement


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name']


class SupplierSerializer(serializers.ModelSerializer):
    class Meta:
        model = Supplier
        fields = ['id', 'name', 'phone', 'email']


class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    branch_name = serializers.CharField(source='branch.name', read_only=True)
    is_low_stock = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            'id', 'branch', 'branch_name', 'category', 'category_name',
            'supplier', 'name', 'sku', 'buying_price', 'selling_price',
            'stock_quantity', 'low_stock_threshold', 'is_low_stock', 'is_active'
        ]

    def get_is_low_stock(self, obj):
        return obj.stock_quantity <= obj.low_stock_threshold


class StockMovementSerializer(serializers.ModelSerializer):
    class Meta:
        model = StockMovement
        fields = ['id', 'product', 'movement_type', 'quantity', 'recorded_by', 'note', 'created_at']
        read_only_fields = ['recorded_by', 'created_at']