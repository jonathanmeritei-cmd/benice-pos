from datetime import datetime
from decimal import Decimal
from django.db.models import Sum
from django.utils import timezone
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from finance.models import Expense
from pos.models import Sale


def _parse_report_date(request):
    raw = request.query_params.get("date")
    if raw:
        try:
            return datetime.strptime(raw, "%Y-%m-%d").date()
        except ValueError:
            pass
    return timezone.localdate()


class ExpenseListCreateAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        target_date = _parse_report_date(request)
        qs = Expense.objects.filter(created_at__date=target_date).order_by("-created_at")
        data = [
            {
                "id": e.id,
                "title": e.title,
                "amount": str(e.amount),
                "payment_method": e.payment_method,
                "time": timezone.localtime(e.created_at).strftime("%H:%M"),
            }
            for e in qs
        ]
        return Response(data)

    def post(self, request):
        title = (request.data.get("title") or "").strip()
        amount_raw = request.data.get("amount")
        payment_method = (request.data.get("payment_method") or "CASH").upper()

        if not title:
            return Response({"error": "Expense title is required."}, status=status.HTTP_400_BAD_REQUEST)
        try:
            amount = Decimal(str(amount_raw))
            if amount <= 0:
                raise ValueError()
        except Exception:
            return Response({"error": "Enter a valid positive amount."}, status=status.HTTP_400_BAD_REQUEST)

        expense = Expense.objects.create(
            title=title,
            amount=amount,
            payment_method=payment_method,
            recorded_by=request.user,
        )
        return Response(
            {
                "id": expense.id,
                "title": expense.title,
                "amount": str(expense.amount),
                "payment_method": expense.payment_method,
            },
            status=status.HTTP_201_CREATED,
        )


class DailyZReportAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        target_date = _parse_report_date(request)
        sales_qs = Sale.objects.filter(created_at__date=target_date)
        expenses_qs = Expense.objects.filter(created_at__date=target_date).order_by("-created_at")

        total_sales = sales_qs.aggregate(total=Sum("total_amount"))["total"] or Decimal("0.00")
        cash_sales = sales_qs.filter(payment_method__iexact="CASH").aggregate(total=Sum("total_amount"))["total"] or Decimal("0.00")
        mpesa_sales = sales_qs.filter(payment_method__iexact="MPESA").aggregate(total=Sum("total_amount"))["total"] or Decimal("0.00")
        total_expenses = expenses_qs.aggregate(total=Sum("amount"))["total"] or Decimal("0.00")
        cash_expenses = expenses_qs.filter(payment_method__iexact="CASH").aggregate(total=Sum("amount"))["total"] or Decimal("0.00")

        net_cash = cash_sales - cash_expenses

        return Response(
            {
                "date": target_date.isoformat(),
                "total_sales": str(total_sales),
                "cash_sales": str(cash_sales),
                "mpesa_sales": str(mpesa_sales),
                "total_expenses": str(total_expenses),
                "net_cash": str(net_cash),
                "expenses": [
                    {
                        "id": e.id,
                        "title": e.title,
                        "amount": str(e.amount),
                        "payment_method": e.payment_method,
                        "time": timezone.localtime(e.created_at).strftime("%H:%M"),
                    }
                    for e in expenses_qs
                ],
            }
        )