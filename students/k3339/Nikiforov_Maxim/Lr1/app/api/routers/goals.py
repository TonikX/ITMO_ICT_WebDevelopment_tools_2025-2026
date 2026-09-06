from fastapi import APIRouter, Response, status
from sqlalchemy import select

from app.api.dependencies import CurrentUser, DbSession
from app.models.goal import Goal
from app.schemas.goal import GoalCreate, GoalRead, GoalUpdate
from app.services.common import apply_changes, get_owned_or_404

router = APIRouter(prefix="/goals", tags=["goals"])


@router.post("", response_model=GoalRead, status_code=status.HTTP_201_CREATED)
def create_goal(payload: GoalCreate, current_user: CurrentUser, db: DbSession) -> Goal:
    item = Goal(user_id=current_user.id, **payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.get("", response_model=list[GoalRead])
def list_goals(current_user: CurrentUser, db: DbSession) -> list[Goal]:
    return list(db.scalars(select(Goal).where(Goal.user_id == current_user.id).order_by(Goal.id)))


@router.get("/{goal_id}", response_model=GoalRead)
def get_goal(goal_id: int, current_user: CurrentUser, db: DbSession) -> Goal:
    return get_owned_or_404(db, Goal, goal_id, current_user.id)


@router.patch("/{goal_id}", response_model=GoalRead)
def update_goal(payload: GoalUpdate, goal_id: int, current_user: CurrentUser, db: DbSession) -> Goal:
    item = get_owned_or_404(db, Goal, goal_id, current_user.id)
    apply_changes(item, payload.model_dump(exclude_unset=True))
    db.commit()
    db.refresh(item)
    return item


@router.delete("/{goal_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_goal(goal_id: int, current_user: CurrentUser, db: DbSession) -> Response:
    db.delete(get_owned_or_404(db, Goal, goal_id, current_user.id))
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
