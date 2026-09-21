from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.models.enums import TransactionType
from app.schemas.account import AccountRead
from app.schemas.category import CategoryRead
from app.schemas.label import LabelRead


class TransactionLabelCreate(BaseModel):
    label_id: int
    confidence: int = Field(default=100, ge=0, le=100)
    note: str | None = Field(default=None, max_length=255)


class TransactionLabelRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    label: LabelRead
    assigned_at: datetime
    confidence: int
    note: str | None


class TransactionBase(BaseModel):
    account_id: int
    category_id: int | None = None
    type: TransactionType
    amount_kopecks: int = Field(gt=0)
    occurred_at: datetime
    merchant: str | None = Field(default=None, max_length=160)
    description: str | None = None


class TransactionCreate(TransactionBase):
    labels: list[TransactionLabelCreate] = Field(default_factory=list)

    @model_validator(mode="after")
    def ensure_unique_labels(self) -> "TransactionCreate":
        label_ids = [item.label_id for item in self.labels]
        if len(label_ids) != len(set(label_ids)):
            raise ValueError("Label ids must be unique")
        return self


class TransactionUpdate(BaseModel):
    account_id: int | None = None
    category_id: int | None = None
    type: TransactionType | None = None
    amount_kopecks: int | None = Field(default=None, gt=0)
    occurred_at: datetime | None = None
    merchant: str | None = Field(default=None, max_length=160)
    description: str | None = None
    labels: list[TransactionLabelCreate] | None = None

    @model_validator(mode="after")
    def require_at_least_one_field(self) -> "TransactionUpdate":
        if not self.model_fields_set:
            raise ValueError("At least one field must be provided")
        if self.labels is not None:
            label_ids = [item.label_id for item in self.labels]
            if len(label_ids) != len(set(label_ids)):
                raise ValueError("Label ids must be unique")
        return self


class TransactionRead(TransactionBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    owner_id: int
    created_at: datetime
    updated_at: datetime


class TransactionDetail(TransactionRead):
    account: AccountRead
    category: CategoryRead | None
    label_links: list[TransactionLabelRead] = Field(default_factory=list)
