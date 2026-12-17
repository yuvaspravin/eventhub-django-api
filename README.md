# EventHub – Event Ticket Booking API

## Project Overview

EventHub is a RESTful backend API built using Django and Django REST Framework. It provides functionality for managing events and handling seat reservations.

Users can browse events, reserve seats, view reservations, and cancel existing reservations. The API validates seat availability and restores seats when a reservation is cancelled.

## Technology Stack

- Python
- Django
- Django REST Framework
- SQLite
- Django ORM
- Postman

## Features

- Create, retrieve, update, and delete events.
- Browse events by status and venue.
- Create event reservations.
- Validate event status and seat availability.
- Prevent reservations exceeding available seats.
- Automatically deduct available seats after successful reservations.
- Cancel reservations and restore available seats.
- Prevent repeated cancellation of reservations.
- Filter reservations by event ID.
- Display the count of confirmed reservations for each event.
- Request logging middleware to record HTTP method, path, response status, and processing time.

## Project Structure

eventhub/
│
├── config/
│ ├── settings.py
│ ├── urls.py
│
├── events/
│ ├── migrations/
│ ├── models.py
│ ├── serializers.py
│ ├── views.py
│ ├── urls.py
│ └── middleware.py
│
├── db.sqlite3
├── manage.py
├── requirements.txt
└── README.md

## Installation and Setup

### 1. Clone the repository

```
git clone YOUR_GITHUB_REPOSITORY_URL
cd eventhub
```

### 2. Create a virtual environment

```
python -m venv .venv
```

### 3. Activate the virtual environment

Windows PowerShell:

```
.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```
pip install -r requirements.txt
```

### 5. Apply database migrations

```
python manage.py migrate
```

### 6. Start the development server

```
python manage.py runserver
```

API base URL:

```
http://127.0.0.1:8000/api/
```

## API Endpoints

### Events

| Method | Endpoint            | Description               |
| ------ | ------------------- | ------------------------- |
| GET    | `/api/events/`      | List all events           |
| POST   | `/api/events/`      | Create an event           |
| GET    | `/api/events/{id}/` | Retrieve an event         |
| PUT    | `/api/events/{id}/` | Update an event           |
| PATCH  | `/api/events/{id}/` | Partially update an event |
| DELETE | `/api/events/{id}/` | Delete an event           |

### Event Filters

| Endpoint                        | Description            |
| ------------------------------- | ---------------------- |
| `/api/events/?status=upcoming`  | Filter by event status |
| `/api/events/?venue=Coimbatore` | Filter by venue        |

### Reservations

| Method | Endpoint                         | Description            |
| ------ | -------------------------------- | ---------------------- |
| GET    | `/api/reservations/`             | List reservations      |
| POST   | `/api/reservations/`             | Create a reservation   |
| GET    | `/api/reservations/{id}/`        | Retrieve a reservation |
| POST   | `/api/reservations/{id}/cancel/` | Cancel a reservation   |

### Reservation Filters

```
/api/reservations/?event_id=1
```

Filters reservations by event ID.

## Reservation Logic

When a reservation is created:

1. Validate that the event is upcoming or ongoing.
2. Validate that at least one seat is requested.
3. Check available seat capacity.
4. Deduct the reserved seats from the event.
5. Create the reservation.

When a reservation is cancelled:

1. Check whether it is already cancelled.
2. Restore the reserved seats to the event.
3. Update the reservation status to cancelled.

The seat deduction and reservation creation are performed inside a database transaction.

## Testing

The API was tested using Postman.

Screenshots demonstrating the API functionality are available in the screenshots/ directory.

Test scenarios include:

- Successful event creation.
- Successful reservation creation.
- Rejection of reservations exceeding available seats.
- Successful reservation cancellation.
- Prevention of repeated cancellation.
- Verification of restored seat availability.
- Event filtering by status and venue.
- Reservation filtering by event ID.
- Request logging middleware verification.

## Database

SQLite is used as the database for this assignment.

## Design Decision

The reservation creation process uses Django's database transaction to ensure that seat deduction and reservation creation succeed or roll back together.

The project uses SQLite as specified in the assignment. Production-grade protection against simultaneous booking requests would require additional database-level concurrency handling.
