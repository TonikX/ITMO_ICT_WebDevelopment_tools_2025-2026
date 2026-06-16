from datetime import date

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.auth.dependencies import get_current_user
from app.database import get_session
from app.enums import ParticipantRole, ParticipantStatus
from app.models import Trip, TripParticipant, User
from app.schemas.trip import TripCreate, TripRead, TripReadDetailed, TripUpdate

router = APIRouter(prefix="/trips", tags=["trips"])


def _get_owned_trip(trip_id: int, user: User, session: Session) -> Trip:
    trip = session.get(Trip, trip_id)
    if not trip:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Trip not found")
    if trip.organizer_id != user.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Not the trip organizer")
    return trip


@router.post("", response_model=TripRead, status_code=status.HTTP_201_CREATED)
def create_trip(
    data: TripCreate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
) -> Trip:
    trip = Trip(**data.model_dump(), organizer_id=current_user.id)
    session.add(trip)
    session.commit()
    session.refresh(trip)

    session.add(
        TripParticipant(
            trip_id=trip.id,
            user_id=current_user.id,
            role=ParticipantRole.organizer.value,
            status=ParticipantStatus.accepted.value,
        )
    )
    session.commit()
    session.refresh(trip)
    return trip


@router.get("", response_model=list[TripRead])
def list_trips(session: Session = Depends(get_session)) -> list[Trip]:
    return session.exec(select(Trip)).all()


@router.get("/search", response_model=list[TripRead])
def search_trips(
    origin: str | None = None,
    destination: str | None = None,
    start_after: date | None = None,
    end_before: date | None = None,
    status_filter: str | None = None,
    session: Session = Depends(get_session),
) -> list[Trip]:
    query = select(Trip)
    if origin:
        query = query.where(Trip.origin == origin)
    if destination:
        query = query.where(Trip.destination == destination)
    if start_after:
        query = query.where(Trip.start_date >= start_after)
    if end_before:
        query = query.where(Trip.end_date <= end_before)
    if status_filter:
        query = query.where(Trip.status == status_filter)
    return session.exec(query).all()


@router.get("/{trip_id}", response_model=TripReadDetailed)
def get_trip(trip_id: int, session: Session = Depends(get_session)) -> Trip:
    trip = session.get(Trip, trip_id)
    if not trip:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Trip not found")
    return trip


@router.patch("/{trip_id}", response_model=TripRead)
def update_trip(
    trip_id: int,
    data: TripUpdate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
) -> Trip:
    trip = _get_owned_trip(trip_id, current_user, session)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(trip, field, value)
    session.add(trip)
    session.commit()
    session.refresh(trip)
    return trip


@router.delete("/{trip_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_trip(
    trip_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
) -> None:
    trip = _get_owned_trip(trip_id, current_user, session)
    session.delete(trip)
    session.commit()
