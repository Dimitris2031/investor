from __future__ import annotations

import math

from ..schemas import RoundUpCreate, RoundUpRule, TransactionEvent
from .store import InMemoryStore


class RoundUpEngine:
    """Business logic for deriving round-up amounts from transaction events."""

    def __init__(self, store: InMemoryStore) -> None:
        self._store = store

    def process_transaction(self, user_id: str, payload: RoundUpCreate) -> dict:
        transaction = TransactionEvent(
            description=payload.description,
            amount=payload.amount,
            currency=payload.currency,
        )
        roundup_amount = self._calculate_roundup(payload.amount, payload.rule)
        roundup = self._store.record_transaction(user_id, transaction, roundup_amount)
        return {
            "transaction": transaction,
            "roundup": roundup,
        }

    def _calculate_roundup(self, amount: float, rule: RoundUpRule) -> float:
        if rule.mode == "nearest":
            diff = math.ceil(amount) - amount
            return round(diff if diff else 0.0, 2)
        if rule.mode == "multiplier":
            multiplier = rule.multiplier or 1
            target = math.ceil(amount / multiplier) * multiplier
            diff = target - amount
            return round(diff if diff else 0.0, 2)
        if rule.mode == "flat":
            return round(rule.flat_amount or 0.0, 2)
        raise ValueError("Unsupported round-up mode")
