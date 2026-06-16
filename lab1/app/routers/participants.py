from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.auth.dependencies import get_current_user
from app.database import get_session
from app.models import Trip, TripParticipant, User
from app.schemas.participant import (
    ParticipantCreate,
    ParticipantRead,
    ParticipantReadWithUser,
    ParticipantUpdate,
)

router = APIRouter(prefix="/trips/{trip_id}/participants", tags=["participants"])


def _get_trip(trip_id: int, session: Session) -> Trip:
    trip = session.get(Trip, trip_id)
    if not trip:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Trip not found")
    return trip


@router.post("", response_model=ParticipantRead, status_code=status.HTTP_201_CREATED)
def add_participant(
    trip_id: int,
    data: ParticipantCreate,
    session: Session = Depends(get_session),
    _: User = Depends(get_current_user),
) -> TripParticipant:
    _get_trip(trip_id, session)
    if not session.get(User, data.user_id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found")

    exists = session.exec(
        select(TripParticipant).where(
            TripParticipant.trip_id == trip_id,
            TripParticipant.user_id == data.user_id,
        )
    ).first()
    if exists:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Already a participant")

    participant = TripParticipant(
        trip_id=trip_id,
        user_id=data.user_id,
        role=data.role.value,
        status=data.status.value,
        note=data.note,
    )
    session.add(participant)
    session.commit()
    session.refresh(participant)
    return participant


@router.get("", response_model=list[ParticipantReadWithUser])
def list_participants(
    trip_id: int, session: Session = Depends(get_session)
) -> list[TripParticipant]:
    _get_trip(trip_id, session)
    return session.exec(
        select(TripParticipant).where(TripParticipant.trip_id == trip_id)
    ).all()


@router.patch("/{participant_id}", response_model=ParticipantRead)
def update_participant(
    trip_id: int,
    participant_id: int,
    data: ParticipantUpdate,
    session: Session = Depends(get_session),
    _: User = Depends(get_current_user),
) -> TripParticipant:
    participant = session.get(TripParticipant, participant_id)
    if not participant or participant.trip_id != trip_id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Participant not found")

    payload = data.model_dump(exclude_unset=True)
    for field in ("role", "status"):
        if field in payload and payload[field] is not None:
            payload[field] = payload[field].value
    for field, value in payload.items():
        setattr(participant, field, value)

    session.add(participant)
    session.commit()
    session.refresh(participant)
    return participant


@router.delete("/{participant_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_participant(
    trip_id: int,
    participant_id: int,
    session: Session = Depends(get_session),
    _: User = Depends(get_current_user),
) -> None:
    participant = session.get(TripParticipant, participant_id)
    if not participant or participant.trip_id != trip_id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Participant not found")
    session.delete(participant)
    session.commit()
