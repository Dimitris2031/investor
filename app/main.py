from __future__ import annotations

from datetime import date
from typing import Annotated, List

from fastapi import Depends, FastAPI, HTTPException, Query, status

from .schemas import (
    Goal,
    GoalUpsert,
    HealthResponse,
    InvestmentInstruction,
    InvestmentRequest,
    LinkedAccount,
    LinkedAccountCreate,
    Portfolio,
    RoundUp,
    RoundUpCreate,
    RoundUpResponse,
    TaxReport,
)
from .services.roundup import RoundUpEngine
from .services.store import InMemoryStore, create_store

app = FastAPI(title="Micro-Investing Round-Up API", version="0.1.0")


def get_store() -> InMemoryStore:
    if not hasattr(app.state, "store"):
        app.state.store = create_store()
    return app.state.store


def get_roundup_engine(store: Annotated[InMemoryStore, Depends(get_store)]) -> RoundUpEngine:
    if not hasattr(app.state, "roundup_engine"):
        app.state.roundup_engine = RoundUpEngine(store)
    return app.state.roundup_engine


@app.get("/health", response_model=HealthResponse)
def health(store: Annotated[InMemoryStore, Depends(get_store)]) -> HealthResponse:
    return HealthResponse(roundups_processed_today=store.get_roundups_processed_today(date.today()))


@app.post("/v1/users/{user_id}/accounts", response_model=LinkedAccount, status_code=status.HTTP_201_CREATED)
def link_account(
    user_id: str, payload: LinkedAccountCreate, store: Annotated[InMemoryStore, Depends(get_store)]
) -> LinkedAccount:
    return store.create_account(user_id, payload)


@app.post(
    "/v1/users/{user_id}/roundups",
    response_model=RoundUp,
    status_code=status.HTTP_201_CREATED,
)
def create_roundup(
    user_id: str,
    payload: RoundUpCreate,
    engine: Annotated[RoundUpEngine, Depends(get_roundup_engine)],
) -> RoundUp:
    event = engine.process_transaction(user_id, payload)
    return event["roundup"]


@app.get("/v1/users/{user_id}/roundups", response_model=RoundUpResponse)
def list_roundups(
    user_id: str,
    store: Annotated[InMemoryStore, Depends(get_store)],
    status_filter: Annotated[str | None, Query(alias="status")] = None,
) -> RoundUpResponse:
    return store.list_roundups(user_id, status=status_filter)


@app.post("/v1/users/{user_id}/invest", response_model=InvestmentInstruction)
def invest(
    user_id: str,
    payload: InvestmentRequest,
    store: Annotated[InMemoryStore, Depends(get_store)],
) -> InvestmentInstruction:
    portfolio = store.get_portfolio(payload.portfolio_id)
    if not portfolio:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Portfolio not found")

    invested_amount = store.mark_roundups_invested(user_id, payload.roundup_ids)
    if invested_amount <= 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No pending round-ups to invest")

    return store.create_investment(user_id, payload, invested_amount)


@app.get("/v1/portfolios", response_model=List[Portfolio])
def get_portfolios(store: Annotated[InMemoryStore, Depends(get_store)]) -> List[Portfolio]:
    return store.list_portfolios()


@app.post("/v1/users/{user_id}/goals", response_model=Goal, status_code=status.HTTP_201_CREATED)
def upsert_goal(
    user_id: str,
    payload: GoalUpsert,
    store: Annotated[InMemoryStore, Depends(get_store)],
) -> Goal:
    return store.upsert_goal(user_id, payload)


@app.get("/v1/reports/tax", response_model=TaxReport)
def tax_report(
    user_id: str,
    year: int,
    store: Annotated[InMemoryStore, Depends(get_store)],
) -> TaxReport:
    return store.generate_tax_report(user_id, year)
