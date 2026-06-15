from datetime import date as Date, datetime


from pydantic import EmailStr
from sqlmodel import SQLModel, Field, Relationship


# подключение

class TransactionTagLink(SQLModel, table=True):
    __tablename__ = "transaction_tag_links"

    transaction_id: int | None = Field(default=None, foreign_key="transactions.id", primary_key=True)
    tag_id: int | None = Field(default=None, foreign_key="tags.id", primary_key=True)
    comment: str | None = Field(default=None, max_length=255)


#User
class User(SQLModel, table=True):
    __tablename__ = "users"
    id: int | None = Field(default=None, primary_key=True)
    username: str = Field(index=True, max_length=50)
    email: str = Field(index=True, unique=True, max_length=100)
    hashed_password: str

    transactions: list["Transaction"] = Relationship(back_populates="user")
    budgets: list["Budget"] = Relationship(back_populates="user")
    goals: list["Goal"] = Relationship(back_populates="user")

class UserCreate(SQLModel):
    username: str
    email: EmailStr
    password: str


class UserRead(SQLModel):
    id: int
    username: str
    email: str


class UserLogin(SQLModel):
    email: EmailStr
    password: str


class UserChangePassword(SQLModel):
    old_password: str
    new_password: str

#Category

class CategoryBase(SQLModel):
    name: str = Field(max_length=100)
    type: str = Field(max_length=100)

class Category(CategoryBase, table=True):
    __tablename__ = "categories"

    id: int | None = Field(default=None, primary_key=True)

    transactions: list["Transaction"] = Relationship(back_populates="category")
    budgets: list["Budget"] = Relationship(back_populates="category")



class CategoryCreate(CategoryBase):
    pass

class CategoryRead(CategoryBase):
    id: int

class CategoryUpdate(SQLModel):
    name: str | None = None
    type: str | None = None

#Transaction

class TransactionBase(SQLModel):
    amount: float = Field(gt=0)
    type: str = Field(max_length=20)
    description: str | None = Field(default=None, max_length=255)
    date: Date = Field(default_factory=Date.today)
    category_id: int = Field(foreign_key="categories.id")


class Transaction(TransactionBase, table=True):
    __tablename__ = "transactions"

    id: int | None = Field(default=None, primary_key=True)

    user_id: int = Field(foreign_key="users.id")

    user: User | None = Relationship(back_populates="transactions")
    category: Category | None = Relationship(back_populates="transactions")
    tags: list["Tag"] = Relationship(back_populates="transactions", link_model=TransactionTagLink)


class TransactionCreate(TransactionBase):
    pass

class TransactionRead(TransactionBase):
    id: int
    user_id: int
    category: CategoryRead | None = None
    tags: list["TagRead"] = Field(default_factory=list)

class TransactionUpdate(SQLModel):
    amount: float | None = Field(default=None, gt=0)
    type: str | None = None
    description: str | None = None
    date: Date | None = None
    category_id: int | None = None

#Budget

class BudgetBase(SQLModel):
    amount_limit: float = Field(gt=0)
    month: str = Field(max_length=10)
    category_id: int = Field(foreign_key="categories.id")

class Budget(BudgetBase, table=True):
    __tablename__ = "budgets"
    id: int | None = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id")

    user: User | None = Relationship(back_populates="budgets")

    category: Category | None = Relationship(back_populates="budgets")


class BudgetCreate(BudgetBase):
    pass

class BudgetRead(BudgetBase):
    id: int
    user_id: int
    category: CategoryRead | None = None

class BudgetUpdate(SQLModel):
    amount_limit: float | None = Field(default=None, gt=0)
    month: str | None = None
    category_id: int | None = None


#Tag

class TagBase(SQLModel):
    name: str = Field(max_length=100)


class Tag(TagBase, table=True):
    __tablename__ = "tags"

    id: int | None = Field(default=None, primary_key=True)

    transactions: list["Transaction"] = Relationship(back_populates="tags", link_model=TransactionTagLink )

class TagCreate(TagBase):
    pass

class TagRead(TagBase):
    id: int

class TagUpdate(SQLModel):
    name: str | None = None


#Goal

class GoalBase(SQLModel):
    title: str = Field(max_length=100)
    target_amount: float = Field(gt=0)
    current_amount: float = Field(default=0, ge=0)
    deadline: Date

class Goal(GoalBase, table=True):
    __tablename__ = "goals"

    id: int | None = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id")

    user: User | None = Relationship(back_populates="goals")

class GoalCreate(GoalBase):
    pass

class GoalRead(GoalBase):
    id: int
    user_id: int

class GoalUpdate(SQLModel):
    title: str | None = None
    target_amount: float | None = Field(default=None, gt=0)
    current_amount: float | None = Field(default=None, ge=0)
    deadline: Date | None = None


# ParsedPage

class ParsedPageBase(SQLModel):
    url: str = Field(max_length=500)
    title: str = Field(max_length=500)
    approach: str = Field(max_length=50)
    parsed_at: datetime = Field(default_factory=datetime.utcnow)


class ParsedPage(ParsedPageBase, table=True):
    __tablename__ = "parsed_pages"

    id: int | None = Field(default=None, primary_key=True)


class ParsedPageCreate(ParsedPageBase):
    pass


class ParsedPageRead(ParsedPageBase):
    id: int




#Token
class Token(SQLModel):
    access_token: str
    token_type: str = "bearer"

class TokenData(SQLModel):
    user_id: int | None = None
#Link Create/Read
class TransactionTagLinkCreate(SQLModel):
    tag_id: int
    comment: str | None = None


class TransactionTagLinkRead(SQLModel):
    transaction_id: int
    tag_id: int
    comment: str | None = None







