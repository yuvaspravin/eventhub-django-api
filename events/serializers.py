
from django.db import transaction
from rest_framework import serializers

from .models import Event, Reservation


class EventSerializer(serializers.ModelSerializer):

    # Read-only computed field for confirmed reservations.
    reservations_count = serializers.SerializerMethodField()

    class Meta:
        model = Event
        fields = [
            'id',
            'title',
            'venue',
            'date',
            'total_seats',
            'available_seats',
            'status',
            'created_at',
            'reservations_count',
        ]

    # Calculate the number of confirmed reservations.
    def get_reservations_count(self, obj):
        return obj.reservations.filter(status='confirmed').count()

    # Validate that available seats do not exceed total seats.
    def validate(self, data):
        total_seats = data.get(
            'total_seats',
            self.instance.total_seats if self.instance else 0
        )

        available_seats = data.get(
            'available_seats',
            self.instance.available_seats if self.instance else 0
        )

        if available_seats > total_seats:
            raise serializers.ValidationError(
                'Available seats cannot exceed total seats.'
            )

        return data


class ReservationSerializer(serializers.ModelSerializer):

    class Meta:
        model = Reservation
        fields = [
            'id',
            'event',
            'attendee_name',
            'attendee_email',
            'seats_reserved',
            'status',
            'created_at',
        ]

        read_only_fields = ['status', 'created_at']

    # Validate that at least one seat is reserved.
    def validate_seats_reserved(self, value):
        if value < 1:
            raise serializers.ValidationError(
                'Must reserve at least 1 seat.'
            )

        return value

    # Validate event status and seat availability.
    def validate(self, data):
        event = data.get(
            'event',
            self.instance.event if self.instance else None
        )

        if event is None:
            raise serializers.ValidationError(
                {'event': 'An event is required.'}
            )

        if event.status not in ('upcoming', 'ongoing'):
            raise serializers.ValidationError(
                f'Cannot reserve seats for a {event.status} event.'
            )

        seats_reserved = data.get(
            'seats_reserved',
            self.instance.seats_reserved if self.instance else 0
        )

        if seats_reserved > event.available_seats:
            raise serializers.ValidationError(
                f'Only {event.available_seats} seat(s) available.'
            )

        return data

    # Deduct seats and create reservation in one transaction.
    @transaction.atomic
    def create(self, validated_data):
        event = validated_data['event']
        seats_reserved = validated_data['seats_reserved']

        event.available_seats -= seats_reserved
        event.save(update_fields=['available_seats'])

        reservation = Reservation.objects.create(**validated_data)

        return reservation
