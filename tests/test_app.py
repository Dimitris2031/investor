from __future__ import annotations

import sys
from pathlib import Path

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.main import app  # noqa: E402

client = TestClient(app)


def test_link_account_and_roundup_flow():
    user_id = "user-123"
    account_payload = {
        "provider": "Plaid",
        "account_mask": "4321",
        "account_type": "checking",
    }
    account_response = client.post(f"/v1/users/{user_id}/accounts", json=account_payload)
    assert account_response.status_code == 201
    account_data = account_response.json()
    assert account_data["provider"] == "Plaid"

    roundup_payload = {
        "description": "Coffee",
        "amount": 4.35,
        "currency": "USD",
    }
    roundup_response = client.post(f"/v1/users/{user_id}/roundups", json=roundup_payload)
    assert roundup_response.status_code == 201
    roundup_data = roundup_response.json()
    assert roundup_data["roundup_amount"] == 0.65

    list_response = client.get(f"/v1/users/{user_id}/roundups")
    assert list_response.status_code == 200
    listed = list_response.json()
    assert listed["total_pending"] == 0.65
    assert len(listed["roundups"]) == 1

    invest_payload = {
        "portfolio_id": "balanced",
        "roundup_ids": [roundup_data["id"]],
    }
    invest_response = client.post(f"/v1/users/{user_id}/invest", json=invest_payload)
    assert invest_response.status_code == 200
    investment_data = invest_response.json()
    assert investment_data["amount"] == 0.65

    pending_after_invest = client.get(f"/v1/users/{user_id}/roundups", params={"status": "pending"})
    assert pending_after_invest.status_code == 200
    assert pending_after_invest.json()["total_pending"] == 0


def test_goal_and_tax_report():
    user_id = "user-456"
    goal_payload = {
        "name": "Vacation",
        "target_amount": 2000,
        "current_amount": 150,
    }
    goal_response = client.post(f"/v1/users/{user_id}/goals", json=goal_payload)
    assert goal_response.status_code == 201
    goal_data = goal_response.json()
    assert goal_data["name"] == "Vacation"

    tax_response = client.get("/v1/reports/tax", params={"user_id": user_id, "year": 2024})
    assert tax_response.status_code == 200
    report = tax_response.json()
    assert report["year"] == 2024
    assert report["total_contributions"] == 0
