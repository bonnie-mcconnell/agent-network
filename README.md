# Trust, but test

Agents that find each other, sign their work, and earn trust by having it checked.
Three of them clean, total and check a messy sales file. Bad agents try to cheat.

**[Watch the demo](AgentNetwork_BonnieMcConnell_Demo.mp4)** (3 minutes, silent) · **[Read the one-page report](REPORT.md)**

## Start here (Windows PowerShell)

You need Python 3. Run these from the project folder.

    py -m venv .venv
    .venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    python demo.py

The demo walks through the whole project. Press Enter to move on.

If PowerShell blocks the activate step, run this first, then try again:

    Set-ExecutionPolicy -Scope Process RemoteSigned

## What the video shows

| Time | What it shows |
|---|---|
| 0:15 | Agent profiles |
| 0:20 | Agents working together, and trust changing who is hired |
| 0:45 | Impersonation, then fake reviews |
| 1:05 | Bad work. The colluding checker is random; it was caught in this run |
| 1:25 | One job with the reason for each decision |
| 1:55 | Dashboard |
| 2:30 | `calc` suspended, so the job stops: no usable totaller is left |
| 2:55 | STOP halts a run |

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