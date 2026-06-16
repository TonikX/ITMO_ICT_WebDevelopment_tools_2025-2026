from enum import Enum


class TripStatus(str, Enum):
    planned = "planned"
    active = "active"
    completed = "completed"
    cancelled = "cancelled"


class ParticipantRole(str, Enum):
    organizer = "organizer"
    companion = "companion"


class ParticipantStatus(str, Enum):
    pending = "pending"
    accepted = "accepted"
    declined = "declined"
