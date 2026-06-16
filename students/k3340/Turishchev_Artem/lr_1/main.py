from datetime import datetime
from typing import List

from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlmodel import Session, select

from async_parser import run_async_parsing
from auth import (
    create_access_token,
    get_current_user,
    get_user_by_email,
    hash_password,
    verify_password,
)
from database import get_session
from multiprocessing_parser import run_multiprocessing_parsing
from models import (
    ChangePassword,
    Evaluation,
    EvaluationCreate,
    EvaluationRead,
    EvaluationUpdate,
    Hackathon,
    HackathonCreate,
    HackathonRead,
    HackathonReadWithRelations,
    HackathonUpdate,
    MessageResponse,
    ParticipantRegistration,
    ParticipantRegistrationCreate,
    ParticipantRegistrationRead,
    ParticipantRegistrationReadWithUser,
    ParseRunResponse,
    ParseUrlsRequest,
    RegistrationStatus,
    Submission,
    SubmissionCreate,
    SubmissionRead,
    SubmissionReadWithRelations,
    SubmissionUpdate,
    Task,
    TaskCreate,
    TaskRead,
    TaskUpdate,
    Team,
    TeamCreate,
    TeamMember,
    TeamMemberCreate,
    TeamMemberRead,
    TeamMemberReadWithUser,
    TeamMemberUpdate,
    TeamRead,
    TeamReadWithMembers,
    TeamUpdate,
    TokenResponse,
    User,
    UserCreate,
    UserLogin,
    UserRead,
    UserReadWithTeams,
    UserRole,
    UserUpdate,
)
from threading_parser import run_threading_parsing

app = FastAPI(title="Hackathon Management API - Final")
bearer_scheme = HTTPBearer(auto_error=False)


def current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    session: Session = Depends(get_session),
) -> User:
    return get_current_user(session, credentials)


def require_organizer(user: User) -> None:
    if user.role != UserRole.organizer:
        raise HTTPException(status_code=403, detail="Organizer role required")


def require_participant(user: User) -> None:
    if user.role != UserRole.participant:
        raise HTTPException(status_code=403, detail="Participant role required")


def get_hackathon_or_404(hackathon_id: int, session: Session) -> Hackathon:
    hackathon = session.get(Hackathon, hackathon_id)
    if not hackathon:
        raise HTTPException(status_code=404, detail="Hackathon not found")
    return hackathon


def ensure_hackathon_owner(hackathon: Hackathon, user: User) -> None:
    require_organizer(user)
    if hackathon.organizer_id != user.id:
        raise HTTPException(status_code=403, detail="Only hackathon organizer can perform this action")


def ensure_approved_registration(hackathon_id: int, user_id: int, session: Session) -> None:
    statement = select(ParticipantRegistration).where(
        ParticipantRegistration.hackathon_id == hackathon_id,
        ParticipantRegistration.user_id == user_id,
        ParticipantRegistration.status == RegistrationStatus.approved,
    )
    if not session.exec(statement).first():
        raise HTTPException(status_code=403, detail="Approved hackathon registration required")


@app.get("/")
def hello() -> str:
    return "Hackathon Management API"


def _validate_urls(urls: List[str]) -> None:
    if not urls:
        raise HTTPException(status_code=400, detail="URL list must not be empty")


@app.post("/parsing/threading", response_model=ParseRunResponse)
def parse_with_threading(data: ParseUrlsRequest) -> dict:
    _validate_urls(data.urls)
    return run_threading_parsing(data.urls)


@app.post("/parsing/multiprocessing", response_model=ParseRunResponse)
def parse_with_multiprocessing(data: ParseUrlsRequest) -> dict:
    _validate_urls(data.urls)
    return run_multiprocessing_parsing(data.urls)


@app.post("/parsing/async", response_model=ParseRunResponse)
async def parse_with_async(data: ParseUrlsRequest) -> dict:
    _validate_urls(data.urls)
    return await run_async_parsing(data.urls)


@app.post("/auth/register", response_model=UserRead)
def register(user: UserCreate, session: Session = Depends(get_session)) -> User:
    if get_user_by_email(session, user.email):
        raise HTTPException(status_code=409, detail="User with this email already exists")

    user_data = user.model_dump(exclude={"password"})
    db_user = User(**user_data, password_hash=hash_password(user.password))
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return db_user


@app.post("/auth/login", response_model=TokenResponse)
def login(credentials: UserLogin, session: Session = Depends(get_session)) -> TokenResponse:
    user = get_user_by_email(session, credentials.email)
    if not user or not verify_password(credentials.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    return TokenResponse(access_token=create_access_token(user))


@app.get("/users/me", response_model=UserReadWithTeams)
def users_me(user: User = Depends(current_user)) -> User:
    return user


@app.patch("/users/me/password", response_model=MessageResponse)
def change_password(
    data: ChangePassword,
    user: User = Depends(current_user),
    session: Session = Depends(get_session),
) -> MessageResponse:
    if not verify_password(data.old_password, user.password_hash):
        raise HTTPException(status_code=400, detail="Old password is incorrect")

    user.password_hash = hash_password(data.new_password)
    session.add(user)
    session.commit()
    return MessageResponse(status=200, message="Password changed")


@app.post("/users", response_model=UserRead)
def user_create(
    user: UserCreate,
    current: User = Depends(current_user),
    session: Session = Depends(get_session),
) -> User:
    require_organizer(current)
    return register(user, session)


@app.get("/users", response_model=List[UserReadWithTeams])
def users_list(
    current: User = Depends(current_user),
    session: Session = Depends(get_session),
) -> List[User]:
    require_organizer(current)
    return list(session.exec(select(User)).all())


@app.get("/users/{user_id}", response_model=UserReadWithTeams)
def user_get(user_id: int, session: Session = Depends(get_session)) -> User:
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@app.patch("/users/{user_id}", response_model=UserRead)
def user_update(
    user_id: int,
    user: UserUpdate,
    current: User = Depends(current_user),
    session: Session = Depends(get_session),
) -> User:
    require_organizer(current)
    db_user = session.get(User, user_id)
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")

    for key, value in user.model_dump(exclude_unset=True).items():
        setattr(db_user, key, value)

    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return db_user


@app.delete("/users/{user_id}", response_model=MessageResponse)
def user_delete(
    user_id: int,
    current: User = Depends(current_user),
    session: Session = Depends(get_session),
) -> MessageResponse:
    require_organizer(current)
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    session.delete(user)
    session.commit()
    return MessageResponse(status=200, message="User deleted")


@app.post("/hackathons", response_model=HackathonRead)
def hackathon_create(
    hackathon: HackathonCreate,
    user: User = Depends(current_user),
    session: Session = Depends(get_session),
) -> Hackathon:
    require_organizer(user)
    db_hackathon = Hackathon.model_validate(hackathon, update={"organizer_id": user.id})
    session.add(db_hackathon)
    session.commit()
    session.refresh(db_hackathon)
    return db_hackathon


@app.get("/hackathons", response_model=List[HackathonRead])
def hackathons_list(session: Session = Depends(get_session)) -> List[Hackathon]:
    return list(session.exec(select(Hackathon)).all())


@app.get("/hackathons/{hackathon_id}", response_model=HackathonReadWithRelations)
def hackathon_get(hackathon_id: int, session: Session = Depends(get_session)) -> Hackathon:
    return get_hackathon_or_404(hackathon_id, session)


@app.patch("/hackathons/{hackathon_id}", response_model=HackathonRead)
def hackathon_update(
    hackathon_id: int,
    hackathon: HackathonUpdate,
    user: User = Depends(current_user),
    session: Session = Depends(get_session),
) -> Hackathon:
    db_hackathon = get_hackathon_or_404(hackathon_id, session)
    ensure_hackathon_owner(db_hackathon, user)

    for key, value in hackathon.model_dump(exclude_unset=True).items():
        setattr(db_hackathon, key, value)

    session.add(db_hackathon)
    session.commit()
    session.refresh(db_hackathon)
    return db_hackathon


@app.delete("/hackathons/{hackathon_id}", response_model=MessageResponse)
def hackathon_delete(
    hackathon_id: int,
    user: User = Depends(current_user),
    session: Session = Depends(get_session),
) -> MessageResponse:
    hackathon = get_hackathon_or_404(hackathon_id, session)
    ensure_hackathon_owner(hackathon, user)

    session.delete(hackathon)
    session.commit()
    return MessageResponse(status=200, message="Hackathon deleted")


@app.post("/hackathons/{hackathon_id}/registrations", response_model=ParticipantRegistrationRead)
def registration_create(
    hackathon_id: int,
    registration: ParticipantRegistrationCreate,
    user: User = Depends(current_user),
    session: Session = Depends(get_session),
) -> ParticipantRegistration:
    require_participant(user)
    get_hackathon_or_404(hackathon_id, session)

    existing = session.exec(
        select(ParticipantRegistration).where(
            ParticipantRegistration.hackathon_id == hackathon_id,
            ParticipantRegistration.user_id == user.id,
        )
    ).first()
    if existing:
        raise HTTPException(status_code=409, detail="Registration already exists")

    db_registration = ParticipantRegistration.model_validate(
        registration,
        update={"hackathon_id": hackathon_id, "user_id": user.id},
    )
    session.add(db_registration)
    session.commit()
    session.refresh(db_registration)
    return db_registration


@app.get("/hackathons/{hackathon_id}/registrations", response_model=List[ParticipantRegistrationReadWithUser])
def registrations_list(
    hackathon_id: int,
    user: User = Depends(current_user),
    session: Session = Depends(get_session),
) -> List[ParticipantRegistration]:
    hackathon = get_hackathon_or_404(hackathon_id, session)
    ensure_hackathon_owner(hackathon, user)
    return list(session.exec(select(ParticipantRegistration).where(ParticipantRegistration.hackathon_id == hackathon_id)).all())


@app.patch("/registrations/{registration_id}/approve", response_model=ParticipantRegistrationRead)
def registration_approve(
    registration_id: int,
    user: User = Depends(current_user),
    session: Session = Depends(get_session),
) -> ParticipantRegistration:
    registration = session.get(ParticipantRegistration, registration_id)
    if not registration:
        raise HTTPException(status_code=404, detail="Registration not found")

    ensure_hackathon_owner(registration.hackathon, user)
    registration.status = RegistrationStatus.approved
    registration.confirmed_at = datetime.utcnow()
    session.add(registration)
    session.commit()
    session.refresh(registration)
    return registration


@app.patch("/registrations/{registration_id}/reject", response_model=ParticipantRegistrationRead)
def registration_reject(
    registration_id: int,
    user: User = Depends(current_user),
    session: Session = Depends(get_session),
) -> ParticipantRegistration:
    registration = session.get(ParticipantRegistration, registration_id)
    if not registration:
        raise HTTPException(status_code=404, detail="Registration not found")

    ensure_hackathon_owner(registration.hackathon, user)
    registration.status = RegistrationStatus.rejected
    registration.confirmed_at = datetime.utcnow()
    session.add(registration)
    session.commit()
    session.refresh(registration)
    return registration


@app.post("/hackathons/{hackathon_id}/tasks", response_model=TaskRead)
def task_create(
    hackathon_id: int,
    task: TaskCreate,
    user: User = Depends(current_user),
    session: Session = Depends(get_session),
) -> Task:
    hackathon = get_hackathon_or_404(hackathon_id, session)
    ensure_hackathon_owner(hackathon, user)

    db_task = Task.model_validate(task, update={"hackathon_id": hackathon_id})
    session.add(db_task)
    session.commit()
    session.refresh(db_task)
    return db_task


@app.get("/hackathons/{hackathon_id}/tasks", response_model=List[TaskRead])
def tasks_list(hackathon_id: int, session: Session = Depends(get_session)) -> List[Task]:
    return list(session.exec(select(Task).where(Task.hackathon_id == hackathon_id)).all())


@app.get("/tasks/{task_id}", response_model=TaskRead)
def task_get(task_id: int, session: Session = Depends(get_session)) -> Task:
    task = session.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.patch("/tasks/{task_id}", response_model=TaskRead)
def task_update(
    task_id: int,
    task: TaskUpdate,
    user: User = Depends(current_user),
    session: Session = Depends(get_session),
) -> Task:
    db_task = session.get(Task, task_id)
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")
    ensure_hackathon_owner(db_task.hackathon, user)

    for key, value in task.model_dump(exclude_unset=True).items():
        setattr(db_task, key, value)

    session.add(db_task)
    session.commit()
    session.refresh(db_task)
    return db_task


@app.delete("/tasks/{task_id}", response_model=MessageResponse)
def task_delete(
    task_id: int,
    user: User = Depends(current_user),
    session: Session = Depends(get_session),
) -> MessageResponse:
    task = session.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    ensure_hackathon_owner(task.hackathon, user)

    session.delete(task)
    session.commit()
    return MessageResponse(status=200, message="Task deleted")


@app.post("/hackathons/{hackathon_id}/teams", response_model=TeamRead)
def team_create(
    hackathon_id: int,
    team: TeamCreate,
    user: User = Depends(current_user),
    session: Session = Depends(get_session),
) -> Team:
    require_participant(user)
    get_hackathon_or_404(hackathon_id, session)
    ensure_approved_registration(hackathon_id, user.id, session)

    db_team = Team.model_validate(team, update={"hackathon_id": hackathon_id})
    session.add(db_team)
    session.commit()
    session.refresh(db_team)

    captain = TeamMember(user_id=user.id, team_id=db_team.id, member_role="captain")
    session.add(captain)
    session.commit()
    return db_team


@app.get("/hackathons/{hackathon_id}/teams", response_model=List[TeamReadWithMembers])
def teams_list(hackathon_id: int, session: Session = Depends(get_session)) -> List[Team]:
    return list(session.exec(select(Team).where(Team.hackathon_id == hackathon_id)).all())


@app.get("/teams/{team_id}", response_model=TeamReadWithMembers)
def team_get(team_id: int, session: Session = Depends(get_session)) -> Team:
    team = session.get(Team, team_id)
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")
    return team


@app.patch("/teams/{team_id}", response_model=TeamRead)
def team_update(
    team_id: int,
    team: TeamUpdate,
    user: User = Depends(current_user),
    session: Session = Depends(get_session),
) -> Team:
    db_team = session.get(Team, team_id)
    if not db_team:
        raise HTTPException(status_code=404, detail="Team not found")
    ensure_hackathon_owner(db_team.hackathon, user)

    for key, value in team.model_dump(exclude_unset=True).items():
        setattr(db_team, key, value)

    session.add(db_team)
    session.commit()
    session.refresh(db_team)
    return db_team


@app.delete("/teams/{team_id}", response_model=MessageResponse)
def team_delete(
    team_id: int,
    user: User = Depends(current_user),
    session: Session = Depends(get_session),
) -> MessageResponse:
    team = session.get(Team, team_id)
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")
    ensure_hackathon_owner(team.hackathon, user)

    session.delete(team)
    session.commit()
    return MessageResponse(status=200, message="Team deleted")


@app.post("/teams/{team_id}/members", response_model=TeamMemberRead)
def team_member_create(
    team_id: int,
    member: TeamMemberCreate,
    user: User = Depends(current_user),
    session: Session = Depends(get_session),
) -> TeamMember:
    team = session.get(Team, team_id)
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")
    require_participant(user)
    ensure_approved_registration(team.hackathon_id, member.user_id, session)

    db_member = TeamMember.model_validate(member, update={"team_id": team_id})
    session.add(db_member)
    session.commit()
    session.refresh(db_member)
    return db_member


@app.get("/teams/{team_id}/members", response_model=List[TeamMemberReadWithUser])
def team_members_list(team_id: int, session: Session = Depends(get_session)) -> List[TeamMember]:
    if not session.get(Team, team_id):
        raise HTTPException(status_code=404, detail="Team not found")
    return list(session.exec(select(TeamMember).where(TeamMember.team_id == team_id)).all())


@app.patch("/teams/{team_id}/members/{user_id}", response_model=TeamMemberRead)
def team_member_update(
    team_id: int,
    user_id: int,
    member: TeamMemberUpdate,
    user: User = Depends(current_user),
    session: Session = Depends(get_session),
) -> TeamMember:
    db_member = session.get(TeamMember, (user_id, team_id))
    if not db_member:
        raise HTTPException(status_code=404, detail="Team member not found")
    ensure_hackathon_owner(db_member.team.hackathon, user)

    for key, value in member.model_dump(exclude_unset=True).items():
        setattr(db_member, key, value)

    session.add(db_member)
    session.commit()
    session.refresh(db_member)
    return db_member


@app.delete("/teams/{team_id}/members/{user_id}", response_model=MessageResponse)
def team_member_delete(
    team_id: int,
    user_id: int,
    user: User = Depends(current_user),
    session: Session = Depends(get_session),
) -> MessageResponse:
    member = session.get(TeamMember, (user_id, team_id))
    if not member:
        raise HTTPException(status_code=404, detail="Team member not found")
    if user.role != UserRole.organizer and user.id != user_id:
        raise HTTPException(status_code=403, detail="Only organizer or member can delete membership")

    session.delete(member)
    session.commit()
    return MessageResponse(status=200, message="Team member deleted")


@app.post("/tasks/{task_id}/submissions", response_model=SubmissionRead)
def submission_create(
    task_id: int,
    submission: SubmissionCreate,
    user: User = Depends(current_user),
    session: Session = Depends(get_session),
) -> Submission:
    require_participant(user)
    task = session.get(Task, task_id)
    team = session.get(Team, submission.team_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")
    if team.hackathon_id != task.hackathon_id:
        raise HTTPException(status_code=400, detail="Team and task belong to different hackathons")
    if not session.get(TeamMember, (user.id, team.id)):
        raise HTTPException(status_code=403, detail="Only team member can upload submission")

    db_submission = Submission.model_validate(
        submission,
        update={"task_id": task_id, "uploaded_by_id": user.id},
    )
    session.add(db_submission)
    session.commit()
    session.refresh(db_submission)
    return db_submission


@app.get("/tasks/{task_id}/submissions", response_model=List[SubmissionRead])
def submissions_list(task_id: int, session: Session = Depends(get_session)) -> List[Submission]:
    return list(session.exec(select(Submission).where(Submission.task_id == task_id)).all())


@app.get("/submissions/{submission_id}", response_model=SubmissionReadWithRelations)
def submission_get(submission_id: int, session: Session = Depends(get_session)) -> Submission:
    submission = session.get(Submission, submission_id)
    if not submission:
        raise HTTPException(status_code=404, detail="Submission not found")
    return submission


@app.patch("/submissions/{submission_id}", response_model=SubmissionRead)
def submission_update(
    submission_id: int,
    submission: SubmissionUpdate,
    user: User = Depends(current_user),
    session: Session = Depends(get_session),
) -> Submission:
    db_submission = session.get(Submission, submission_id)
    if not db_submission:
        raise HTTPException(status_code=404, detail="Submission not found")
    if not session.get(TeamMember, (user.id, db_submission.team_id)):
        raise HTTPException(status_code=403, detail="Only team member can update submission")

    for key, value in submission.model_dump(exclude_unset=True).items():
        setattr(db_submission, key, value)

    session.add(db_submission)
    session.commit()
    session.refresh(db_submission)
    return db_submission


@app.delete("/submissions/{submission_id}", response_model=MessageResponse)
def submission_delete(
    submission_id: int,
    user: User = Depends(current_user),
    session: Session = Depends(get_session),
) -> MessageResponse:
    submission = session.get(Submission, submission_id)
    if not submission:
        raise HTTPException(status_code=404, detail="Submission not found")
    if not session.get(TeamMember, (user.id, submission.team_id)):
        raise HTTPException(status_code=403, detail="Only team member can delete submission")

    session.delete(submission)
    session.commit()
    return MessageResponse(status=200, message="Submission deleted")


@app.post("/submissions/{submission_id}/evaluations", response_model=EvaluationRead)
def evaluation_create(
    submission_id: int,
    evaluation: EvaluationCreate,
    user: User = Depends(current_user),
    session: Session = Depends(get_session),
) -> Evaluation:
    require_organizer(user)
    submission = session.get(Submission, submission_id)
    if not submission:
        raise HTTPException(status_code=404, detail="Submission not found")
    ensure_hackathon_owner(submission.task.hackathon, user)

    db_evaluation = Evaluation.model_validate(
        evaluation,
        update={"submission_id": submission_id, "judge_id": user.id},
    )
    session.add(db_evaluation)
    session.commit()
    session.refresh(db_evaluation)
    return db_evaluation


@app.get("/submissions/{submission_id}/evaluations", response_model=List[EvaluationRead])
def evaluations_list(submission_id: int, session: Session = Depends(get_session)) -> List[Evaluation]:
    return list(session.exec(select(Evaluation).where(Evaluation.submission_id == submission_id)).all())


@app.patch("/evaluations/{evaluation_id}", response_model=EvaluationRead)
def evaluation_update(
    evaluation_id: int,
    evaluation: EvaluationUpdate,
    user: User = Depends(current_user),
    session: Session = Depends(get_session),
) -> Evaluation:
    db_evaluation = session.get(Evaluation, evaluation_id)
    if not db_evaluation:
        raise HTTPException(status_code=404, detail="Evaluation not found")
    if db_evaluation.judge_id != user.id:
        raise HTTPException(status_code=403, detail="Only evaluation author can update it")

    for key, value in evaluation.model_dump(exclude_unset=True).items():
        setattr(db_evaluation, key, value)

    session.add(db_evaluation)
    session.commit()
    session.refresh(db_evaluation)
    return db_evaluation


@app.delete("/evaluations/{evaluation_id}", response_model=MessageResponse)
def evaluation_delete(
    evaluation_id: int,
    user: User = Depends(current_user),
    session: Session = Depends(get_session),
) -> MessageResponse:
    evaluation = session.get(Evaluation, evaluation_id)
    if not evaluation:
        raise HTTPException(status_code=404, detail="Evaluation not found")
    if evaluation.judge_id != user.id:
        raise HTTPException(status_code=403, detail="Only evaluation author can delete it")

    session.delete(evaluation)
    session.commit()
    return MessageResponse(status=200, message="Evaluation deleted")
