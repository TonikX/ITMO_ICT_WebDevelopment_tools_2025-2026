from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.api.deps import CurrentUser, DbSession
from app.api.routers.accounts import get_account_or_404
from app.models.goal import SavingsGoal
from app.schemas.goal import SavingsGoalCreate, SavingsGoalDetail, SavingsGoalUpdate

router = APIRouter(prefix="/goals", tags=["goals"])


def validate_goal_progress(current_amount_kopecks: int, target_amount_kopecks: int) -> None:
    if current_amount_kopecks > target_amount_kopecks:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current kopecks value cannot be greater than target kopecks value",
        )


def get_goal_or_404(db: DbSession, goal_id: int, owner_id: int) -> SavingsGoal:
    goal = db.scalar(
        select(SavingsGoal)
        .options(selectinload(SavingsGoal.account))
        .where(SavingsGoal.id == goal_id, SavingsGoal.owner_id == owner_id)
    )
    if goal is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Savings goal not found")
    return goal


def _validate_account(db: DbSession, owner_id: int, account_id: int | None) -> None:
    if account_id is not None:
        get_account_or_404(db, account_id, owner_id)


@router.post("", response_model=SavingsGoalDetail, status_code=status.HTTP_201_CREATED)
def create_goal(payload: SavingsGoalCreate, db: DbSession, current_user: CurrentUser) -> SavingsGoal:
    _validate_account(db, current_user.id, payload.account_id)
    validate_goal_progress(payload.current_amount_kopecks, payload.target_amount_kopecks)
    goal = SavingsGoal(owner_id=current_user.id, **payload.model_dump())
    db.add(goal)
    db.commit()
    return get_goal_or_404(db, goal.id, current_user.id)


@router.get("", response_model=list[SavingsGoalDetail])
def list_goals(db: DbSession, current_user: CurrentUser) -> list[SavingsGoal]:
    return list(
        db.scalars(
            select(SavingsGoal)
            .options(selectinload(SavingsGoal.account))
            .where(SavingsGoal.owner_id == current_user.id)
            .order_by(SavingsGoal.id)
        )
    )


@router.get("/{goal_id}", response_model=SavingsGoalDetail)
def read_goal(goal_id: int, db: DbSession, current_user: CurrentUser) -> SavingsGoal:
    return get_goal_or_404(db, goal_id, current_user.id)


@router.patch("/{goal_id}", response_model=SavingsGoalDetail)
def update_goal(goal_id: int, payload: SavingsGoalUpdate, db: DbSession, current_user: CurrentUser) -> SavingsGoal:
    goal = get_goal_or_404(db, goal_id, current_user.id)
    data = payload.model_dump(exclude_unset=True)
    if "account_id" in data:
        _validate_account(db, current_user.id, data["account_id"])
    next_target_amount_kopecks = data.get("target_amount_kopecks", goal.target_amount_kopecks)
    next_current_amount_kopecks = data.get("current_amount_kopecks", goal.current_amount_kopecks)
    validate_goal_progress(next_current_amount_kopecks, next_target_amount_kopecks)
    for field, value in data.items():
        setattr(goal, field, value)
    db.commit()
    return get_goal_or_404(db, goal_id, current_user.id)


@router.delete("/{goal_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_goal(goal_id: int, db: DbSession, current_user: CurrentUser) -> None:
    goal = get_goal_or_404(db, goal_id, current_user.id)
    db.delete(goal)
    db.commit()
