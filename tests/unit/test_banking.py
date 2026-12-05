import pytest

from app.demo_application.banking import BankingError, SyntheticBank


def test_transfer_and_idempotency():
    bank = SyntheticBank()
    source, destination = bank.create_account(), bank.create_account("0")
    first = bank.transfer(source.account_id, destination.account_id, "25", "USD", "key-1")
    again = bank.transfer(source.account_id, destination.account_id, "25", "USD", "key-1")
    assert first.transaction_id == again.transaction_id
    assert source.balance == 975


def test_transfer_rejects_insufficient_funds():
    bank = SyntheticBank()
    source, destination = bank.create_account("5"), bank.create_account("0")
    with pytest.raises(BankingError, match="Insufficient"):
        bank.transfer(source.account_id, destination.account_id, "10", "USD", "key-2")


def test_seeded_defect_is_opt_in():
    safe = SyntheticBank()
    defective = SyntheticBank(defects_enabled=True)
    assert safe.defects_enabled is False
    assert defective.defects_enabled is True
