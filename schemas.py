from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class CustomerCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    balance: Decimal = Field(ge=0)
    phone_number: str | None = Field(default=None, max_length=20)


class CustomerResponse(CustomerCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)


class TransactionCreate(BaseModel):
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)


class TransactionResponse(BaseModel):
    id: int
    customer_id: int
    transaction_type: str
    amount: Decimal
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TransactionResult(BaseModel):
    message: str
    customer_id: int
    balance: Decimal
    transaction_id: int


class TransferCreate(BaseModel):
    sender_id: int = Field(gt=0)
    receiver_id: int = Field(gt=0)

    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)


class TransferResponse(BaseModel):
    id: int
    sender_id: int
    receiver_id: int
    amount: Decimal
    idempotency_key: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
