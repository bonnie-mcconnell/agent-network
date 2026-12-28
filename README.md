# Trust, but test

Agents that find each other, sign their work, and earn trust by having it checked.
Three of them clean, total and check a messy sales file. Bad agents try to cheat.

## Start here (Windows PowerShell)

    py -m venv .venv
    .venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    python demo.py

The demo walks through the whole project. Press Enter to move on.

## Run one part

| Command | What you see |
|---|---|
| `python main.py` | One job, with the reason for every decision |
| `python main.py --processes` | The same job, each agent in its own process |
| `python -m attacks` | All three attacks |
| `python -m attacks.impersonation` | Impersonation only |
| `python -m attacks.fake_reviews` | Fake reviews only |
| `python -m attacks.bad_work` | Bad work only |
| `python -m pytest` | The tests |

## Stay in control

Start the web page in one terminal and a slow job in another, then press Stop.

    python -m network.dashboard      (open http://127.0.0.1:8000)
    python main.py --slow

The same controls work from the command line:

    python -m network.console timeline
    python -m network.console stop            (start to resume)
    python -m network.console suspend calc    (resume calc to undo)
    python -m network.console approve Otgo Otago
    python -m network.console verify-log

## Where to look

| Requirement | Code |
|---|---|
| Profiles, owners, permissions | `network/registry.py`, `network/owners.py` |
| Finding a partner | `hire` in `network/team.py` |
| Teamwork | `run_job` in `network/team.py`, `agents/` |
| Trust | `network/trust.py`, `judging.py`, `audit.py`, `reviews.py` |
| Human control | `network/control.py`, `dashboard.py` |
| Attacks | `attacks/` |

## Optional AI model

Everything runs without one. To use a hosted model, get a key from console.groq.com:

    $env:AI_API_KEY="your key"
    python main.py

The model chooses between equally ranked agents and suggests what an unknown region
means. A person approves every suggestion. Never put the key in a file.
