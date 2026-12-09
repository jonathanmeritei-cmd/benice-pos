from rest_framework import permissions, viewsets
from .models import Category, Product, StockMovement, Supplier
from .serializers import CategorySerializer, ProductSerializer, StockMovementSerializer, SupplierSerializer


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.IsAuthenticated]


class SupplierViewSet(viewsets.ModelViewSet):
    queryset = Supplier.objects.all()
    serializer_class = SupplierSerializer
    permission_classes = [permissions.IsAuthenticated]


class ProductViewSet(viewsets.ModelViewSet):
    serializer_class = ProductSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = Product.objects.select_related('branch', 'category', 'supplier').filter(is_active=True)
        branch_id = self.request.query_params.get('branch')
        search = self.request.query_params.get('search')
        if branch_id:
            qs = qs.filter(branch_id=branch_id)
        if search:
            qs = qs.filter(name__icontains=search) | qs.filter(sku__icontains=search)
        return qs.order_by('name')


class StockMovementViewSet(viewsets.ModelViewSet):
    queryset = StockMovement.objects.select_related('product', 'recorded_by').order_by('-created_at')
    serializer_class = StockMovementSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        movement = serializer.save(recorded_by=self.request.user)
        product = movement.product
        if movement.movement_type == StockMovement.MovementType.RESTOCK:
            product.stock_quantity += abs(movement.quantity)
        elif movement.movement_type == StockMovement.MovementType.SALE:
            product.stock_quantity = max(0, product.stock_quantity - abs(movement.quantity))
        else:
            product.stock_quantity = max(0, product.stock_quantity + movement.quantity)
        product.save(update_fields=['stock_quantity'])