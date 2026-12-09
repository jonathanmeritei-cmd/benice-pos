from decimal import Decimal
import math
from django.utils import timezone
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import CyberService, JobTicket
from .serializers import CyberServiceSerializer, JobTicketSerializer


class CyberServiceViewSet(viewsets.ModelViewSet):
    queryset = CyberService.objects.filter(is_active=True).order_by('name')
    serializer_class = CyberServiceSerializer
    permission_classes = [permissions.IsAuthenticated]


class JobTicketViewSet(viewsets.ModelViewSet):
    serializer_class = JobTicketSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = JobTicket.objects.select_related('branch', 'operator', 'service').order_by('-created_at')
        branch_id = self.request.query_params.get('branch')
        ticket_status = self.request.query_params.get('status')
        if branch_id:
            qs = qs.filter(branch_id=branch_id)
        if ticket_status:
            qs = qs.filter(status=ticket_status)
        return qs

    def perform_create(self, serializer):
        operator = self.request.user if self.request.user.is_authenticated else None
        serializer.save(operator=operator)

    @action(detail=True, methods=['post'])
    def start_timer(self, request, pk=None):
        ticket = self.get_object()
        ticket.start_time = timezone.now()
        ticket.end_time = None
        ticket.status = JobTicket.Status.IN_PROGRESS
        ticket.save(update_fields=['start_time', 'end_time', 'status'])
        return Response(self.get_serializer(ticket).data)

    @action(detail=True, methods=['post'])
    def stop_timer(self, request, pk=None):
        ticket = self.get_object()
        if not ticket.start_time:
            return Response(
                {"detail": "Timer has not been started for this job ticket."},
                status=status.HTTP_400_BAD_REQUEST
            )
        ticket.end_time = timezone.now()
        elapsed_seconds = max(1, (ticket.end_time - ticket.start_time).total_seconds())
        minutes = math.ceil(elapsed_seconds / 60.0)
        ticket.quantity = Decimal(str(minutes))
        ticket.status = JobTicket.Status.READY_FOR_PAYMENT
        ticket.save()
        return Response(self.get_serializer(ticket).data)