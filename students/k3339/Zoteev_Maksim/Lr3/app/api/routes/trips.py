from fastapi import APIRouter, HTTPException, status
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.api.deps import CurrentUserDep, SessionDep
from app.models import Trip, TripParticipantLink, TripStop
from app.schemas.trip import (
    TripCreate,
    TripDetails,
    TripParticipantCreate,
    TripParticipantRead,
    TripParticipantUpdate,
    TripShortRead,
    TripStopCreate,
    TripStopRead,
    TripStopUpdate,
    TripUpdate,
)
from app.services.serializers import get_trip_with_details, serialize_trip_details

router = APIRouter(prefix="/trips", tags=["trips"])


async def get_trip_or_404(session: AsyncSession, trip_id: int) -> Trip:
    trip = await session.get(Trip, trip_id)
    if trip is None:
        raise HTTPException(status_code=404, detail="Trip not found")
    return trip


async def get_stop_or_404(session: AsyncSession, stop_id: int) -> TripStop:
    stop = await session.get(TripStop, stop_id)
    if stop is None:
        raise HTTPException(status_code=404, detail="Trip stop not found")
    return stop


async def get_participant_or_404(
    session: AsyncSession, participant_id: int
) -> TripParticipantLink:
    participant = await session.get(TripParticipantLink, participant_id)
    if participant is None:
        raise HTTPException(status_code=404, detail="Participant not found")
    return participant


@router.get("", response_model=list[TripShortRead])
async def list_trips(session: SessionDep) -> list[TripShortRead]:
    result = await session.exec(select(Trip))
    trips = result.all()
    return [TripShortRead.model_validate(trip) for trip in trips]


@router.get("/{trip_id}", response_model=TripDetails)
async def get_trip(trip_id: int, session: SessionDep) -> TripDetails:
    trip = await get_trip_with_details(session, trip_id)
    return serialize_trip_details(trip)


@router.post("", response_model=TripShortRead, status_code=status.HTTP_201_CREATED)
async def create_trip(
    payload: TripCreate,
    current_user: CurrentUserDep,
    session: SessionDep,
) -> TripShortRead:
    if current_user.id is None:
        raise HTTPException(status_code=500, detail="Current user id is missing")

    trip = Trip(organizer_id=current_user.id, **payload.model_dump())
    session.add(trip)
    await session.commit()
    await session.refresh(trip)
    return TripShortRead.model_validate(trip)


@router.patch("/{trip_id}", response_model=TripShortRead)
async def update_trip(
    trip_id: int,
    payload: TripUpdate,
    current_user: CurrentUserDep,
    session: SessionDep,
) -> TripShortRead:
    trip = await get_trip_or_404(session, trip_id)
    if trip.organizer_id != current_user.id:
        raise HTTPException(status_code=403, detail="Only organizer can update trip")

    data = payload.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(trip, key, value)

    session.add(trip)
    await session.commit()
    await session.refresh(trip)
    return TripShortRead.model_validate(trip)


@router.delete("/{trip_id}")
async def delete_trip(
    trip_id: int,
    current_user: CurrentUserDep,
    session: SessionDep,
) -> dict[str, bool]:
    trip = await get_trip_or_404(session, trip_id)
    if trip.organizer_id != current_user.id:
        raise HTTPException(status_code=403, detail="Only organizer can delete trip")
    await session.delete(trip)
    await session.commit()
    return {"ok": True}


@router.post("/{trip_id}/stops", response_model=TripStopRead, status_code=201)
async def create_trip_stop(
    trip_id: int,
    payload: TripStopCreate,
    current_user: CurrentUserDep,
    session: SessionDep,
) -> TripStopRead:
    trip = await get_trip_or_404(session, trip_id)
    if trip.organizer_id != current_user.id:
        raise HTTPException(status_code=403, detail="Only organizer can add stops")

    stop = TripStop(trip_id=trip_id, **payload.model_dump())
    session.add(stop)
    await session.commit()
    await session.refresh(stop)
    return TripStopRead.model_validate(stop)


@router.patch("/stops/{stop_id}", response_model=TripStopRead)
async def update_trip_stop(
    stop_id: int,
    payload: TripStopUpdate,
    current_user: CurrentUserDep,
    session: SessionDep,
) -> TripStopRead:
    stop = await get_stop_or_404(session, stop_id)
    trip = await get_trip_or_404(session, stop.trip_id)
    if trip.organizer_id != current_user.id:
        raise HTTPException(status_code=403, detail="Only organizer can update stops")

    data = payload.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(stop, key, value)

    session.add(stop)
    await session.commit()
    await session.refresh(stop)
    return TripStopRead.model_validate(stop)


@router.delete("/stops/{stop_id}")
async def delete_trip_stop(
    stop_id: int,
    current_user: CurrentUserDep,
    session: SessionDep,
) -> dict[str, bool]:
    stop = await get_stop_or_404(session, stop_id)
    trip = await get_trip_or_404(session, stop.trip_id)
    if trip.organizer_id != current_user.id:
        raise HTTPException(status_code=403, detail="Only organizer can delete stops")
    await session.delete(stop)
    await session.commit()
    return {"ok": True}


@router.post(
    "/{trip_id}/participants", response_model=TripParticipantRead, status_code=201
)
async def add_trip_participant(
    trip_id: int,
    payload: TripParticipantCreate,
    current_user: CurrentUserDep,
    session: SessionDep,
) -> TripParticipantRead:
    trip = await get_trip_or_404(session, trip_id)
    if payload.user_id != current_user.id and trip.organizer_id != current_user.id:
        raise HTTPException(status_code=403, detail="Cannot add another participant")

    statement = select(TripParticipantLink).where(
        TripParticipantLink.trip_id == trip_id,
        TripParticipantLink.user_id == payload.user_id,
    )
    result = await session.exec(statement)
    if result.first() is not None:
        raise HTTPException(status_code=400, detail="Participant already exists")

    participant = TripParticipantLink(trip_id=trip_id, **payload.model_dump())
    session.add(participant)
    await session.commit()
    await session.refresh(participant)
    return TripParticipantRead.model_validate(participant)


@router.patch("/participants/{participant_id}", response_model=TripParticipantRead)
async def update_trip_participant(
    participant_id: int,
    payload: TripParticipantUpdate,
    current_user: CurrentUserDep,
    session: SessionDep,
) -> TripParticipantRead:
    participant = await get_participant_or_404(session, participant_id)
    trip = await get_trip_or_404(session, participant.trip_id)
    if participant.user_id != current_user.id and trip.organizer_id != current_user.id:
        raise HTTPException(status_code=403, detail="Cannot update this participant")

    data = payload.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(participant, key, value)

    session.add(participant)
    await session.commit()
    await session.refresh(participant)
    return TripParticipantRead.model_validate(participant)


@router.delete("/participants/{participant_id}")
async def delete_trip_participant(
    participant_id: int,
    current_user: CurrentUserDep,
    session: SessionDep,
) -> dict[str, bool]:
    participant = await get_participant_or_404(session, participant_id)
    trip = await get_trip_or_404(session, participant.trip_id)
    if participant.user_id != current_user.id and trip.organizer_id != current_user.id:
        raise HTTPException(status_code=403, detail="Cannot delete this participant")
    await session.delete(participant)
    await session.commit()
    return {"ok": True}
