from decimal import Decimal
from django.db import transaction
from rest_framework import serializers
from cyber.models import JobTicket
from inventory.models import Product, StockMovement
from .models import Payment, Sale, SaleItem


class SaleItemInputSerializer(serializers.Serializer):
    product_id = serializers.IntegerField(required=False, allow_null=True)
    job_ticket_id = serializers.IntegerField(required=False, allow_null=True)
    description = serializers.CharField(max_length=200, required=False, allow_blank=True)
    quantity = serializers.DecimalField(max_digits=8, decimal_places=2, default=Decimal('1.00'))
    unit_price = serializers.DecimalField(max_digits=10, decimal_places=2, required=False)


class CheckoutSerializer(serializers.Serializer):
    branch_id = serializers.IntegerField()
    customer_name = serializers.CharField(max_length=100, default="Walk-in Customer", required=False)
    customer_phone = serializers.CharField(max_length=20, required=False, allow_blank=True)
    payment_method = serializers.ChoiceField(choices=Sale.PaymentMethod.choices, default=Sale.PaymentMethod.CASH)
    mpesa_receipt = serializers.CharField(max_length=50, required=False, allow_blank=True)
    items = SaleItemInputSerializer(many=True, min_length=1)

    @transaction.atomic
    def create(self, validated_data):
        request = self.context.get('request')
        user = request.user if request and request.user.is_authenticated else None

        sale = Sale.objects.create(
            branch_id=validated_data['branch_id'],
            cashier=user,
            customer_name=validated_data.get('customer_name') or "Walk-in Customer",
            customer_phone=validated_data.get('customer_phone', ''),
            payment_method=validated_data['payment_method'],
            is_paid=True,
        )

        grand_total = Decimal('0.00')

        for raw_item in validated_data['items']:
            qty = Decimal(str(raw_item.get('quantity', '1.00')))
            product = None
            job_ticket = None
            description = raw_item.get('description', '').strip()
            unit_price = raw_item.get('unit_price')

            if raw_item.get('product_id'):
                product = Product.objects.select_for_update().get(pk=raw_item['product_id'])
                if product.stock_quantity < int(qty):
                    raise serializers.ValidationError(
                        f"Insufficient stock for {product.name}. Available: {product.stock_quantity}"
                    )
                product.stock_quantity -= int(qty)
                product.save(update_fields=['stock_quantity'])

                StockMovement.objects.create(
                    product=product,
                    movement_type=StockMovement.MovementType.SALE,
                    quantity=-int(qty),
                    recorded_by=user,
                    note=f"Sale {sale.receipt_number}"
                )

                description = description or product.name
                unit_price = unit_price if unit_price is not None else product.selling_price

            elif raw_item.get('job_ticket_id'):
                job_ticket = JobTicket.objects.select_for_update().get(pk=raw_item['job_ticket_id'])
                job_ticket.status = JobTicket.Status.PAID
                job_ticket.save(update_fields=['status'])

                description = description or f"Job {job_ticket.ticket_number} - {job_ticket.service.name}"
                unit_price = unit_price if unit_price is not None else job_ticket.unit_price
                qty = job_ticket.quantity

            else:
                if not description or unit_price is None:
                    raise serializers.ValidationError(
                        "Custom line items require both description and unit_price."
                    )

            sale_item = SaleItem.objects.create(
                sale=sale,
                product=product,
                job_ticket=job_ticket,
                description=description,
                quantity=qty,
                unit_price=unit_price,
                subtotal=qty * unit_price,
            )
            grand_total += sale_item.subtotal

        sale.total_amount = grand_total
        sale.save(update_fields=['total_amount'])

        Payment.objects.create(
            sale=sale,
            method=sale.payment_method,
            amount=grand_total,
            mpesa_receipt=validated_data.get('mpesa_receipt', '').strip(),
            phone_number=sale.customer_phone,
            status=Payment.Status.COMPLETED,
        )

        return sale


class SaleItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = SaleItem
        fields = ['id', 'product', 'job_ticket', 'description', 'quantity', 'unit_price', 'subtotal']


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ['id', 'method', 'amount', 'mpesa_receipt', 'phone_number', 'status', 'created_at']


class SaleSerializer(serializers.ModelSerializer):
    items = SaleItemSerializer(many=True, read_only=True)
    payments = PaymentSerializer(many=True, read_only=True)
    cashier_name = serializers.CharField(source='cashier.username', read_only=True)
    branch_name = serializers.CharField(source='branch.name', read_only=True)

    class Meta:
        model = Sale
        fields = [
            'id', 'receipt_number', 'branch', 'branch_name', 'cashier',
            'cashier_name', 'customer_name', 'customer_phone', 'total_amount',
            'payment_method', 'is_paid', 'created_at', 'items', 'payments'
        ]