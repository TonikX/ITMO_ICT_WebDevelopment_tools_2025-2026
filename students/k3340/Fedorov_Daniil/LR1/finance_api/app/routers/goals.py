from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.auth_utils import get_current_user
from app.connection import get_session
from app.models import Goal, GoalCreate, GoalRead, GoalUpdate, User

router = APIRouter(prefix="/goals", tags=["Goals"])

@router.post("/", response_model=GoalRead)
def create_goal(
    goal_data: GoalCreate,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    goal = Goal.model_validate(goal_data,update={"user_id": current_user.id})

    session.add(goal)
    session.commit()
    session.refresh(goal)

    return goal

@router.get("/", response_model=list[GoalRead])
def get_goals(
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    goals = session.exec(select(Goal).where(Goal.user_id == current_user.id)).all()

    return goals

@router.get("/{goal_id}", response_model=GoalRead)
def get_goal(
    goal_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    goal = session.get(Goal, goal_id)

    if goal is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Goal not found")

    if goal.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You do not have access to this goal")

    return goal


@router.patch("/{goal_id}", response_model=GoalRead)
def update_goal(
    goal_id: int,
    goal_data: GoalUpdate,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    goal = session.get(Goal, goal_id)

    if goal is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Goal not found")

    if goal.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You do not have access to this goal")

    goal_dict = goal_data.model_dump(exclude_unset=True)

    for key, value in goal_dict.items():
        setattr(goal, key, value)

    session.add(goal)
    session.commit()
    session.refresh(goal)

    return goal


@router.delete("/{goal_id}")
def delete_goal(
    goal_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    goal = session.get(Goal, goal_id)

    if goal is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Goal not found")

    if goal.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You do not have access to this goal")

    session.delete(goal)
    session.commit()

    return {"message": "Goal deleted successfully"}