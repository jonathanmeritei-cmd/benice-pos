from rest_framework import serializers
from .models import CyberService, JobTicket


class CyberServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = CyberService
        fields = ['id', 'name', 'pricing_model', 'unit_price', 'is_active']


class JobTicketSerializer(serializers.ModelSerializer):
    service_name = serializers.CharField(source='service.name', read_only=True)
    pricing_model = serializers.CharField(source='service.pricing_model', read_only=True)
    operator_name = serializers.CharField(source='operator.username', read_only=True)

    class Meta:
        model = JobTicket
        fields = [
            'id', 'ticket_number', 'branch', 'operator', 'operator_name',
            'customer_name', 'customer_phone', 'service', 'service_name',
            'pricing_model', 'station_number', 'start_time', 'end_time',
            'quantity', 'unit_price', 'total_amount', 'status', 'notes', 'created_at'
        ]
        read_only_fields = ['ticket_number', 'operator', 'total_amount', 'created_at']