from __future__ import annotations

from collections import defaultdict
from datetime import date
from typing import DefaultDict, Dict, Iterable, List
from uuid import UUID

from ..schemas import (
    Goal,
    GoalUpsert,
    InvestmentInstruction,
    InvestmentRequest,
    LinkedAccount,
    LinkedAccountCreate,
    Portfolio,
    RoundUp,
    RoundUpResponse,
    TaxReport,
    TransactionEvent,
)


class InMemoryStore:
    """Simple in-memory store to simulate persistence for the API prototype."""

    def __init__(self) -> None:
        self._accounts: DefaultDict[str, List[LinkedAccount]] = defaultdict(list)
        self._transactions: DefaultDict[str, List[TransactionEvent]] = defaultdict(list)
        self._roundups: DefaultDict[str, List[RoundUp]] = defaultdict(list)
        self._investments: DefaultDict[str, List[InvestmentInstruction]] = defaultdict(list)
        self._goals: DefaultDict[str, List[Goal]] = defaultdict(list)
        self._portfolios: Dict[str, Portfolio] = {
            "conservative": Portfolio(
                id="conservative",
                name="Capital Preservation",
                description="70% bonds, 20% dividend stocks, 10% cash equivalents",
                risk_level="conservative",
                weights={"bonds": 0.7, "equities": 0.2, "cash": 0.1},
                expected_return=0.04,
            ),
            "balanced": Portfolio(
                id="balanced",
                name="Balanced Growth",
                description="50% global equities, 40% bonds, 10% alternatives",
                risk_level="balanced",
                weights={"equities": 0.5, "bonds": 0.4, "alternatives": 0.1},
                expected_return=0.06,
            ),
            "growth": Portfolio(
                id="growth",
                name="Aggressive Growth",
                description="80% equities, 15% thematic ETFs, 5% crypto",
                risk_level="growth",
                weights={"equities": 0.8, "thematic": 0.15, "crypto": 0.05},
                expected_return=0.1,
            ),
        }
        self._daily_roundup_counter: DefaultDict[date, int] = defaultdict(int)

    # Accounts -----------------------------------------------------------------
    def create_account(self, user_id: str, payload: LinkedAccountCreate) -> LinkedAccount:
        account = LinkedAccount(
            provider=payload.provider,
            account_mask=payload.account_mask,
            account_type=payload.account_type,
        )
        self._accounts[user_id].append(account)
        return account

    # Transactions & Round-Ups -------------------------------------------------
    def record_transaction(
        self, user_id: str, transaction: TransactionEvent, roundup_amount: float
    ) -> RoundUp:
        self._transactions[user_id].append(transaction)
        roundup = RoundUp(
            transaction_id=transaction.id,
            purchase_amount=transaction.amount,
            roundup_amount=roundup_amount,
            currency=transaction.currency,
        )
        self._roundups[user_id].append(roundup)
        self._daily_roundup_counter[transaction.occurred_at.date()] += 1
        return roundup

    def list_roundups(self, user_id: str, status: str | None = None) -> RoundUpResponse:
        roundups = self._roundups[user_id]
        filtered = [r for r in roundups if status is None or r.status == status]
        currency = filtered[0].currency if filtered else "USD"
        return RoundUpResponse(
            total_pending=roundups_total(filtered),
            currency=currency,
            roundups=filtered,
        )

    def mark_roundups_invested(self, user_id: str, roundup_ids: Iterable[UUID]) -> float:
        total = 0.0
        for roundup in self._roundups[user_id]:
            if roundup.id in roundup_ids and roundup.status != "invested":
                roundup.status = "invested"
                total += roundup.roundup_amount
        return round(total, 2)

    # Investments ---------------------------------------------------------------
    def create_investment(
        self, user_id: str, payload: InvestmentRequest, amount: float
    ) -> InvestmentInstruction:
        instruction = InvestmentInstruction(
            portfolio_id=payload.portfolio_id,
            amount=amount,
        )
        self._investments[user_id].append(instruction)
        return instruction

    # Goals --------------------------------------------------------------------
    def upsert_goal(self, user_id: str, payload: GoalUpsert) -> Goal:
        if payload.id:
            for idx, goal in enumerate(self._goals[user_id]):
                if goal.id == payload.id:
                    updated = Goal(
                        id=goal.id,
                        name=payload.name,
                        target_amount=payload.target_amount,
                        current_amount=payload.current_amount,
                        due_date=payload.due_date,
                        created_at=goal.created_at,
                    )
                    self._goals[user_id][idx] = updated
                    return updated
        goal = Goal(
            name=payload.name,
            target_amount=payload.target_amount,
            current_amount=payload.current_amount,
            due_date=payload.due_date,
        )
        self._goals[user_id].append(goal)
        return goal

    # Portfolios ----------------------------------------------------------------
    def list_portfolios(self) -> List[Portfolio]:
        return list(self._portfolios.values())

    def get_portfolio(self, portfolio_id: str) -> Portfolio | None:
        return self._portfolios.get(portfolio_id)

    # Tax reporting -------------------------------------------------------------
    def generate_tax_report(self, user_id: str, year: int) -> TaxReport:
        contributions = sum(
            investment.amount
            for investment in self._investments[user_id]
            if investment.created_at.year == year
        )
        gains = contributions * 0.05  # simplistic placeholder
        return TaxReport(
            year=year,
            total_contributions=round(contributions, 2),
            total_gains=round(gains, 2),
            recommendations=[
                "Review tax-loss harvesting opportunities",
                "Consider maxing out retirement account contributions",
            ],
        )

    # Health -------------------------------------------------------------------
    def get_roundups_processed_today(self, day: date) -> int:
        return self._daily_roundup_counter[day]


def roundups_total(roundups: Iterable[RoundUp]) -> float:
    return round(sum(r.roundup_amount for r in roundups), 2)


def create_store() -> InMemoryStore:
    return InMemoryStore()
