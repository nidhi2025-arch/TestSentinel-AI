from pydantic import BaseModel, Field


class AccountCreate(BaseModel):
    balance: str = "1000.00"
    currency: str = Field(default="USD", min_length=3, max_length=3)


class TransferRequest(BaseModel):
    source_account: str
    destination_account: str
    amount: str
    currency: str
    idempotency_key: str = Field(min_length=1, max_length=128)
