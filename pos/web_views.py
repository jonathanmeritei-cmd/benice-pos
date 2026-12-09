from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, render
from django.views.decorators.cache import never_cache

from .models import Sale


@login_required
@never_cache
def pos_terminal_view(request):
    return render(request, "pos/terminal.html", {})


@login_required
@never_cache
def receipt_detail_view(request, receipt_number):
    sale = get_object_or_404(
        Sale.objects.prefetch_related("items__product"),
        receipt_number=receipt_number,
    )
    context = {
        "sale": sale,
        "copy_list": ["CUSTOMER COPY", "BUSINESS COPY"],
    }
    return render(request, "pos/receipt.html", context)


def manifest_view(request):
    data = {
        "name": "Be-Nice Computers POS & Cyber Terminal",
        "short_name": "Be-Nice POS",
        "start_url": "/pos/",
        "display": "standalone",
        "background_color": "#091d42",
        "theme_color": "#0b2559",
        "icons": [],
    }
    return JsonResponse(data)


def service_worker_view(request):
    sw_js = "self.addEventListener('install', function () { self.skipWaiting(); });\n"
    return HttpResponse(sw_js, content_type="application/javascript")