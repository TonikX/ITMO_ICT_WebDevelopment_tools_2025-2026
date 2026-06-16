from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.auth.dependencies import get_current_user
from app.database import get_session
from app.models import RoutePoint, Trip, User
from app.schemas.route import RoutePointCreate, RoutePointRead, RoutePointUpdate

router = APIRouter(tags=["route-points"])


@router.post(
    "/trips/{trip_id}/route-points",
    response_model=RoutePointRead,
    status_code=status.HTTP_201_CREATED,
)
def add_route_point(
    trip_id: int,
    data: RoutePointCreate,
    session: Session = Depends(get_session),
    _: User = Depends(get_current_user),
) -> RoutePoint:
    if not session.get(Trip, trip_id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Trip not found")
    point = RoutePoint(trip_id=trip_id, **data.model_dump())
    session.add(point)
    session.commit()
    session.refresh(point)
    return point


@router.get("/trips/{trip_id}/route-points", response_model=list[RoutePointRead])
def list_route_points(
    trip_id: int, session: Session = Depends(get_session)
) -> list[RoutePoint]:
    return session.exec(
        select(RoutePoint)
        .where(RoutePoint.trip_id == trip_id)
        .order_by(RoutePoint.order_index)
    ).all()


@router.patch("/route-points/{point_id}", response_model=RoutePointRead)
def update_route_point(
    point_id: int,
    data: RoutePointUpdate,
    session: Session = Depends(get_session),
    _: User = Depends(get_current_user),
) -> RoutePoint:
    point = session.get(RoutePoint, point_id)
    if not point:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Route point not found")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(point, field, value)
    session.add(point)
    session.commit()
    session.refresh(point)
    return point


@router.delete("/route-points/{point_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_route_point(
    point_id: int,
    session: Session = Depends(get_session),
    _: User = Depends(get_current_user),
) -> None:
    point = session.get(RoutePoint, point_id)
    if not point:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Route point not found")
    session.delete(point)
    session.commit()
