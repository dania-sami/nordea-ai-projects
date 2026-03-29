# Financial Copilot

Financial Copilot is a portfolio-level decision support system I built to demonstrate how AI can be applied in a regulated financial environment without sacrificing explainability, control, or engineering quality.

The project combines transaction analytics, deterministic risk checks, retrieval over policy notes, and an LLM abstraction layer to generate grounded financial guidance. I designed it as a production-style backend rather than a notebook project because I wanted to show system thinking, not just model experimentation.

## Why I built this

I wanted to build something closer to how AI should look in a bank:
- grounded in structured data
- explainable to end users and stakeholders
- modular enough to deploy and extend
- designed with clear interfaces between analytics, risk logic, retrieval, and generation

This is not a generic chatbot. It is an AI-assisted financial decision system with guardrails.

## What the system does

- loads transaction data into a backend service
- produces portfolio overviews and monthly spending signals
- detects recurring merchants and anomalous spending patterns
- applies deterministic risk checks for discretionary spend and trend acceleration
- retrieves relevant policy notes and control guidance
- answers financial questions using grounded facts instead of free-form generation
- explains individual transactions with supporting evidence and related history

## Architecture

The codebase is organized into clear layers:
- **API layer** for service endpoints
- **Repository layer** for transaction access
- **Service layer** for ingestion, insights, retrieval, risk evaluation, and assistant behavior
- **Provider layer** for the LLM interface so generation can be swapped without changing the business logic
- **UI layer** for a lightweight Streamlit demo

## Core design choices

### 1. Grounded generation
The assistant does not generate unsupported advice. It first gathers structured facts from transaction history, then retrieves policy context, then composes a response.

### 2. Explainability by default
Every answer can be traced back to observable account behavior such as top categories, recurring merchants, and monthly spend changes.

### 3. Deterministic risk checks
I added explicit risk rules for outlier spend, discretionary spikes, and recurring charges. This makes the system more suitable for real-world financial settings where traceability matters.

### 4. Production-style structure
The project uses a modular backend, typed models, tests, environment-based configuration, and clear service boundaries.

## API endpoints

- `GET /api/health` — service health
- `POST /api/ingest` — load sample transaction data
- `GET /api/overview` — monthly financial overview and insights
- `POST /api/assistant` — grounded Q&A over financial behavior
- `POST /api/explain` — explain a specific transaction

## Example questions

- Why did my spending increase this month?
- How can I save more next month?
- What recurring charges should I review?
- Is there anything unusual in my recent spending?

## Local setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
PYTHONPATH=src uvicorn app.main:app --reload
```

The API will be available at `http://127.0.0.1:8000` and the docs at `http://127.0.0.1:8000/docs`.

To launch the demo UI:

```bash
PYTHONPATH=src streamlit run src/ui.py
```

## Run tests

```bash
PYTHONPATH=src pytest
```

## What I would add next

If I extended this further, I would add:
- role-based access control and audit logging
- model monitoring and drift checks
- real embedding-based retrieval and document versioning
- a production LLM provider with prompt versioning and evaluation harnesses
- event-driven ingestion and deployment via container orchestration

## Project goals

This project reflects how I like to build systems: start from the business problem, design for reliability, and use AI where it adds measurable value.
