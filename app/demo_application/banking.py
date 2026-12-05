"""Synthetic in-memory banking API domain with explicitly opt-in seeded defects."""

from dataclasses import dataclass, field
from decimal import Decimal
from threading import RLock
from uuid import uuid4


class BankingError(ValueError):
    """Expected synthetic banking domain error."""


@dataclass
class Account:
    account_id: str
    currency: str
    balance: Decimal
    active: bool = True


@dataclass
class Transaction:
    transaction_id: str
    source_account: str
    destination_account: str
    amount: Decimal
    currency: str
    status: str
    idempotency_key: str


@dataclass
class SyntheticBank:
    daily_limit: Decimal = Decimal("5000.00")
    defects_enabled: bool = False
    accounts: dict[str, Account] = field(default_factory=dict)
    transactions: list[Transaction] = field(default_factory=list)
    idempotency: dict[str, Transaction] = field(default_factory=dict)
    _lock: RLock = field(default_factory=RLock)

    def create_account(self, balance: str = "1000.00", currency: str = "USD") -> Account:
        if currency not in {"USD", "EUR", "GBP", "INR"}:
            raise BankingError("Unsupported currency")
        value = Decimal(balance)
        if value < 0:
            raise BankingError("Initial balance cannot be negative")
        account = Account(f"SYN-{uuid4().hex[:10].upper()}", currency, value)
        self.accounts[account.account_id] = account
        return account

    def transfer(
        self, source_id: str, destination_id: str, amount: str, currency: str, idempotency_key: str
    ) -> Transaction:
        value = Decimal(amount)
        if not value.is_finite() or value <= 0:
            raise BankingError("Amount must be positive")
        if not idempotency_key or len(idempotency_key) > 128:
            raise BankingError("A valid idempotency key is required")
        with self._lock:
            if idempotency_key in self.idempotency and not self.defects_enabled:
                return self.idempotency[idempotency_key]
            source, destination = self.accounts.get(source_id), self.accounts.get(destination_id)
            if source is None or destination is None or not source.active or not destination.active:
                raise BankingError("Active source and destination accounts are required")
            if currency != source.currency or currency != destination.currency:
                raise BankingError("Currency mismatch")
            total_today = sum(
                (t.amount for t in self.transactions if t.source_account == source_id), Decimal(0)
            )
            over_limit = total_today + value > self.daily_limit
            if self.defects_enabled and self.daily_limit == Decimal("5000.00"):
                over_limit = total_today + value > self.daily_limit + Decimal("1.00")
            if over_limit:
                raise BankingError("Daily transaction limit exceeded")
            if value > source.balance:
                raise BankingError("Insufficient funds")
            source.balance -= value
            destination.balance += value
            transaction = Transaction(
                uuid4().hex, source_id, destination_id, value, currency, "completed", idempotency_key
            )
            self.transactions.append(transaction)
            self.idempotency[idempotency_key] = transaction
            return transaction
