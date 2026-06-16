from pydantic import BaseModel, EmailStr


class ProfileRead(BaseModel):
    id: int
    full_name: str
    city: str
    bio: str


class UserRead(BaseModel):
    id: int
    email: EmailStr
    username: str
    is_active: bool
    profile: ProfileRead | None = None
