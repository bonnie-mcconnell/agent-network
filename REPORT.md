# Trust, but test: a network for AI agents

**What it does.** Three agents turn a messy sales file into regional totals. The cleaner leads: it cleans the rows and hires a totaller by skill and reputation. The network assigns a checker, so the cleaner never picks its own judge. A person approves owners, each owner signs their agent's profile, and every reply is signed. An optional AI model helps the cleaner choose partners; without it, fixed rules do.

**Why reputation is hard to cheat.** Good checked work earns 5 and bad work costs 20. Reviews need a passed job and a different owner. A new agent inherits its owner's low score.

**My extra feature: traps in real work.** Next to each real claim, the checker is sent a copy with a rule deliberately broken. It doesn't know which one is real, and approving the broken one gives it away. The network never needs the right answer. The idea came from AI, after its earlier audit turned out to be easy to spot.

## Attacks (everyone starts at 50)

| Attack | What happened | Attacker's score |
|---|---|---|
| Take another agent's name | Blocked | 40 |
| Sign a reply as another agent | Blocked | 30 |
| 20 fake accounts write reviews | None counted | first 40, last 0 |
| Return zeros as finished work | Caught, job reassigned | 30 |
| Checker approves everything | Caught | 30 |
| **Two owners trade jobs and reviews** | **Gets through** | rises to 85 |
| **Checker secretly helps a bad worker** | **Gets through about half the time** | rises to 55 |
| **Checker rejects correct cleaning** | **Gets through** with one good checker | stays 50; honest cleaner drops to 30 |
| **Owner adds a spare agent early** (not in the scripts) | **Gets through** | spare stays 50 |

Two more checkers from other owners, acting as a jury, stop the false rejection, unless they collude.

**Human control.** A local web page shows who did what and why, and can stop everything or suspend one agent. Edits to the log are detected.

**Limits and what I left out.** Owner identity rests on a person's approval. Attacks run inside one program; `--processes` separates agents but is not a sandbox. Scores reset on restart, and the log can't detect a cut-off ending. Reviews appear only in the attack scripts. I haven't tested the real AI model. I left out networking between machines to keep the trust rules small enough to test.

## AI log

**Used for:** explaining signatures, dataclasses and JSON; reviewing code; writing most of the network, attacks, tests and this report. I wrote the signing functions and the first registry and reputation code.

**What it got wrong:** anyone could claim any owner; one crash stopped the network; its audit was easy to spot; its traps could punish an honest checker; bad input rows punished honest agents; decimal numbers such as 500.0 got honest agents punished.

**What I changed or rejected:** I rejected its first recommendation, a different problem, and its suggestion of running a model on my laptop.
