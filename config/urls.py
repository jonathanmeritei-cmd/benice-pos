from django.conf import settings
from django.contrib import admin
from django.http import HttpResponse
from django.urls import include, path
from django.views.generic import RedirectView
from rest_framework.routers import DefaultRouter

from cyber.views import CyberServiceViewSet, JobTicketViewSet
from finance.views import DailyZReportAPIView, ExpenseListCreateAPIView
from inventory.views import (
    CategoryViewSet,
    ProductViewSet,
    StockMovementViewSet,
    SupplierViewSet,
)
from pos.views import CheckoutAPIView, SaleViewSet
from pos.web_views import pos_terminal_view, receipt_detail_view


def manifest_view(request):
    manifest_path = settings.BASE_DIR / "static" / "manifest.json"
    return HttpResponse(
        manifest_path.read_text(encoding="utf-8"),
        content_type="application/manifest+json",
    )


def service_worker_view(request):
    sw_path = settings.BASE_DIR / "static" / "service-worker.js"
    response = HttpResponse(
        sw_path.read_text(encoding="utf-8"),
        content_type="application/javascript",
    )
    response["Service-Worker-Allowed"] = "/"
    return response


router = DefaultRouter()
router.register(r"inventory/categories", CategoryViewSet, basename="category")
router.register(r"inventory/suppliers", SupplierViewSet, basename="supplier")
router.register(r"inventory/products", ProductViewSet, basename="product")
router.register(r"inventory/movements", StockMovementViewSet, basename="stock-movement")
router.register(r"cyber/services", CyberServiceViewSet, basename="cyber-service")
router.register(r"cyber/tickets", JobTicketViewSet, basename="job-ticket")
router.register(r"pos/sales", SaleViewSet, basename="sale")

urlpatterns = [
    path("", RedirectView.as_view(url="/pos/", permanent=False)),
    path("manifest.json", manifest_view, name="manifest"),
    path("service-worker.js", service_worker_view, name="service-worker"),
    path("admin/", admin.site.urls),
    path("api/", include(router.urls)),
    path("api/pos/checkout/", CheckoutAPIView.as_view(), name="api-pos-checkout"),
    path("api/finance/expenses/", ExpenseListCreateAPIView.as_view(), name="api-finance-expenses"),
    path("api/finance/z-report/", DailyZReportAPIView.as_view(), name="api-finance-z-report"),
    path("pos/", pos_terminal_view, name="pos-terminal"),
    path("receipt/<str:receipt_number>/", receipt_detail_view, name="receipt-detail"),
]
