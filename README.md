# Micro-Investing Round-Up Platform

Micro-Investing Round-Up is a product concept for a hands-off investing experience that automatically rounds up everyday card purchases and invests the spare change into curated portfolios. The goal of this repository is to document the product vision, architecture, roadmap, **and now provide a functional reference API prototype** that reflects the documented system design.

## Problem

Many consumers want to invest but feel overwhelmed by jargon, research, and manual portfolio management. They want an easy way to start, stay consistent, and grow their wealth without becoming financial experts.

## Solution Overview

The platform:

- Connects securely to users' bank accounts and payment cards.
- Rounds up each transaction to the nearest whole currency amount and invests the spare change.
- Allocates funds into diversified portfolios (ETFs, bonds, stocks, or crypto) that match each user's risk profile.
- Offers premium automation, insights, and goal-based planning features.

## Key Features

- **Account aggregation:** Bank and card connectivity via open banking/fintech aggregators.
- **Round-up engine:** Real-time purchase monitoring with configurable round-up rules.
- **Managed portfolios:** Pre-built ETF/bond/stock/crypto mixes mapped to risk levels.
- **AI-guided advice:** Personalized portfolio recommendations and goal suggestions.
- **Tax optimization:** Reporting, harvesting suggestions, and jurisdiction-specific insights.
- **Goal planning:** Automated contributions for vacations, homes, retirement, or custom targets.
- **Spending insights:** Analytics dashboards for cash flow and investment growth.
- **Partner API:** White-label round-up + investing service for other fintech apps.

## Monetization Strategy

1. Subscription tiers ($3–$10/month) for advanced automation and analytics.
2. Assets-under-management fees (e.g., 0.25%) on invested balances.
3. Affiliate programs with banks, payment providers, and financial service partners.

## Repository Structure

- `app/` – FastAPI implementation of the reference round-up API prototype.
- `docs/product_overview.md` – Market context, personas, and feature set.
- `docs/system_architecture.md` – Technical architecture, data flows, and security considerations.
- `docs/roadmap.md` – Phased delivery plan for MVP, premium features, and partner integrations.
- `tests/` – Automated tests covering the happy-path API flows.
- `requirements.txt` – Runtime dependencies for the API prototype.
- `requirements-dev.txt` – Development-only dependencies.

## Running the Prototype API

The reference implementation models the core services described in the architecture document: account linking, round-up processing, portfolio selection, goal tracking, and tax reporting. It uses in-memory storage to keep the prototype lightweight while demonstrating service boundaries.

1. Create and activate a virtual environment (example uses `venv`):

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt -r requirements-dev.txt
   ```

3. Launch the FastAPI app:

   ```bash
   uvicorn app.main:app --reload
   ```

4. Explore the interactive API docs at [http://localhost:8000/docs](http://localhost:8000/docs).

## Running Tests

Execute the automated tests to validate the round-up and investing flow:

```bash
pytest
```

## Next Steps

1. Validate market demand and compliance requirements per target region.
2. Prototype bank connectivity and transaction ingestion pipeline.
3. Build an MVP mobile/web app focusing on onboarding, round-ups, and portfolio funding.
4. Layer in premium insights, AI recommendations, and third-party integrations.
