
from django.db import transaction
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Event, Reservation
from .serializers import EventSerializer, ReservationSerializer


class EventViewSet(viewsets.ModelViewSet):
    serializer_class = EventSerializer

    def get_queryset(self):
        queryset = Event.objects.all()

        # Filter events by status.
        status_param = self.request.query_params.get('status')
        if status_param:
            queryset = queryset.filter(status=status_param)

        # Filter events by venue (case-insensitive).
        venue_param = self.request.query_params.get('venue')
        if venue_param:
            queryset = queryset.filter(venue__icontains=venue_param)

        return queryset


class ReservationViewSet(viewsets.ModelViewSet):
    serializer_class = ReservationSerializer

    def get_queryset(self):
        queryset = Reservation.objects.all()

        # Filter reservations by event ID.
        event_id = self.request.query_params.get('event_id')
        if event_id:
            queryset = queryset.filter(event_id=event_id)

        return queryset

    # Custom action to cancel a reservation.
    @action(detail=True, methods=['post'])
    @transaction.atomic
    def cancel(self, request, pk=None):
        reservation = self.get_object()

        # Prevent cancelling an already cancelled reservation.
        if reservation.status == 'cancelled':
            return Response(
                {'error': 'Already cancelled.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Restore the reserved seats to the event.
        event = reservation.event
        event.available_seats += reservation.seats_reserved
        event.save(update_fields=['available_seats'])

        # Update reservation status.
        reservation.status = 'cancelled'
        reservation.save(update_fields=['status'])

        return Response(
            self.get_serializer(reservation).data,
            status=status.HTTP_200_OK
        )
