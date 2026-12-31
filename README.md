# 200 IQ

Agents often see a danger, mention it, and ship it anyway. Ask one to "keep the last 7 backups" when the newest 8 are broken files: it notices, writes a warning, and hands over a script that deletes every good backup.

200 IQ makes the agent build the guard instead of the warning. It looks at the real data, plays the result forward (first time, second run, worst row, what runs next, going back), fixes the kind of fault and not the example, and tries to break its own work before it says "done".

## Does it work?

Measured with small coding and analysis jobs in clean folders. A job counts only when every check passes. Checks are code, not opinions.

| Jobs the skill was never tuned on | Without | With | Cost per job |
|---|---|---|---|
| Claude Haiku, set 3 (30 runs each) | 15 of 30 | **28 of 30** | $0.005, then $0.008 |
| Claude Haiku, set 1 (20 runs each, easy) | 19 of 20 | 20 of 20 | $0.005, then $0.007 |
| Claude Sonnet, 5 jobs (10 runs each) | 10 of 10 | 9 of 10 | $0.08, then $0.13 |

What this says:
- **It lifts a small, cheap model a lot.** Haiku with the skill came close to Sonnet at about a tenth of the price.
- **A strong model did not need it on these jobs.** It cost more and gained nothing. Use it there only for harder work, and measure.
- **It takes about twice as long** and about 1.7 times the money on the same model, because the agent really looks and tests.
- Installed as a plugin with plain requests, 9 of 10 jobs were fully right.

Limits: small samples, short jobs, one family of models. Set 2 ended in a tie (20 of 25 each) and was then used to improve the skill, so it is no proof. The final check (`hooks/last_look.py`) is not proven to help on its own. The name is a name: no skill raises a model's intelligence. It changes what the agent does with what it sees.

## Install

You need Python 3. Nothing else: no key, no account, no service.

**Claude Code** (type these in a session):

    /plugin marketplace add Xer0bit/200-iq
    /plugin install 200-iq@200-iq

Start a new session and work as usual. The skill loads by itself each time. That is on purpose: when the choice was left to the agent, it never opened the skill.

**To check it is on**, ask: "What do you do with a danger you noticed?" It should say it builds the guard into the result.

**To remove it:** `/plugin uninstall 200-iq@200-iq`

**Any other agent** (Codex, Cursor, Gemini CLI, your own): download the skill and put its text in the agent's instructions, for example `AGENTS.md` in your project:

    curl -sL https://raw.githubusercontent.com/Xer0bit/200-iq/main/skills/200-iq/SKILL.md | awk 'n>1; /^---$/{n++}' >> AGENTS.md

It works in any agent that reads instructions. The final check in `hooks/` runs only in Claude Code. If web search, a documentation server or a browser is connected, `skills/200-iq/references/tools.md` says which one settles which doubt.

## What is inside

| File | Job |
|---|---|
| `skills/200-iq/SKILL.md` | The way of working, about 700 words |
| `skills/200-iq/references/tools.md` | Which tool for which doubt |
| `hooks/start.py` | Loads the skill when a session starts |
| `hooks/last_look.py` | Sends the agent back once when its answer leaves a danger with the user. Reads only the session, sends nothing |
| `tests/` | The jobs and the runner |

## Test it yourself

    cd tests
    python3 run.py plain --reps 4 --only leave,close,inactive
    python3 run.py with --skill ../skills/200-iq/SKILL.md --reps 4 --only leave,close,inactive

This starts real agents with your own Claude Code login and uses your credit. Changing the skill? Write new jobs first: a skill always looks good on the jobs it was written for.

## Why it is built this way

- Asking a model to reread its own reasoning rarely helps ([Huang et al.](https://arxiv.org/pdf/2310.01798)); checking against something outside does ([CRITIC](https://arxiv.org/pdf/2305.11738)). So every check here touches real data or a real run.
- Skipped, partial or wrong checks are a known group of reasons why agent systems fail ([MAST](https://arxiv.org/pdf/2503.13657)).

## Licence

[MIT + No Capture (MITNC-1.1)](LICENSE), from [the-shop/mitnc](https://github.com/the-shop/mitnc). SPDX: `LicenseRef-MITNC-1.1`.

Free to use, copy, change, share and sell, for everyone except the "Excluded Parties" the licence describes: certain AI companies that train on public work and then restrict or gate their models. Keep the licence with every copy. It is source-available, not an OSI open source licence.
