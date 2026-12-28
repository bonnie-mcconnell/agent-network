# Agent network

Three agents clean, total and check messy sales data. They sign their work, hire
partners by reputation, and a person can stop or overrule them.

## Where each requirement lives

| Requirement | Code |
|---|---|
| Profiles, owners, permissions | `network/registry.py`, `network/owners.py` |
| Discovery without a person | `Network.hire` in `network/team.py` |
| Teamwork | `Network.run_job`, `agents/` |
| Trust | `network/trust.py`, `audit.py`, `reviews.py` |
| Human control | `network/control.py`, `dashboard.py` |
| Three attacks | `attacks/` |

## Setup (PowerShell)

    py -m venv .venv
    .venv\Scripts\Activate.ps1
    pip install -r requirements.txt

## Run

    python main.py
    python -m attacks                         (all three, in order)
    python -m attacks.impersonation
    python -m attacks.fake_reviews
    python -m attacks.bad_work
    python -m pytest

## Human control (works from a second terminal)

    python -m network.dashboard               (web page at 127.0.0.1:8000)
    python main.py --slow                     (time to press STOP)
    python -m network.console timeline
    python -m network.console stop            (start to resume)
    python -m network.console suspend calc    (resume calc to undo)
    python -m network.console approve Otgo Otago
    python -m network.console verify-log

## Optional AI model

Everything runs without it. To let a hosted model make the lead agent's choices,
create a free key at console.groq.com, then in PowerShell:

    $env:AI_API_KEY="your key"
    python main.py

`AI_MODEL` and `AI_BASE_URL` select another OpenAI-compatible service. The model
only chooses between equally ranked agents and suggests region names for a person
to approve. Only made-up data is sent.
