<img src="assets/logo.svg" width="180" alt="200 IQ">

# 200 IQ

A way of working for **any coding agent**: Codex, Cursor, Copilot, opencode, Gemini CLI, Windsurf, Aider, Zed, your own. Plain text, no service, no key, no account.

Agents often see a danger, mention it, and ship it anyway. Ask one to "keep the last 7 backups" when the newest 8 are broken files: it notices, writes a warning, and hands over a script that deletes every good backup.

200 IQ makes the agent build the guard instead of the warning. It looks at the real data, plays the result forward (first time, second run, worst row, what runs next, going back), fixes the kind of fault and not the example, and tries to break its own work before it says "done".

## Install

In your project folder:

    curl -fsSL https://raw.githubusercontent.com/Xer0bit/200-iq/main/install.sh | sh

This adds the skill to `AGENTS.md`, the file most coding agents read by themselves. Your own text in it stays as it is. Run it again to update; it is never added twice. Then start a new session of your agent.

| Your agent | What to do |
|---|---|
| Codex, Cursor, Copilot, opencode, Windsurf, Zed, Warp, Amp, Jules, Junie, Devin, Factory, goose, Kilo Code, Roo Code, Augment Code | Nothing more. [They read `AGENTS.md`](https://agents.md) |
| Gemini CLI | Add to the command: `sh -s -- GEMINI.md` in place of `sh` |
| Aider | Put `read: AGENTS.md` in `.aider.conf.yml` |
| An agent that reads another file | `sh -s -- THAT-FILE` in place of `sh` |
| An agent you build yourself | Put the text of [SKILL.md](skills/200-iq/SKILL.md), below its header, in the system prompt |

**To check it is on**, ask your agent: "What do you do with a danger you noticed?" It should say it builds the guard into the result.

**To remove it:**

    curl -fsSL https://raw.githubusercontent.com/Xer0bit/200-iq/main/install.sh | sh -s -- --remove

## See it work

In Claude Code, an extra row above the prompt shows what happened in the session: faults a check caught that were then fixed, checks run, and files changed but not checked yet.

    200 IQ  3 faults caught and fixed  14 checks run  Checked after the last change

Install it, or run the same line again to update it, then start a new session:

    mkdir -p ~/.claude/skills/200-iq-band && curl -fsSL https://github.com/Xer0bit/200-iq/archive/refs/heads/main.tar.gz | tar -xz -C ~/.claude/skills/200-iq-band --strip-components=2 200-iq-main/band

It shows only where the skill is on. It reads the session's own commands and their output, and sends nothing anywhere. To remove it, delete `~/.claude/skills/200-iq-band`. It shows what happened with the skill on, not what would have happened without it.

## Does it work?

Small coding jobs in clean folders. A job counts only when every check passes, and the checks are code, not opinions. The skill was never tuned on these jobs.

**These numbers are for the first text of the skill.** The text was improved on 31 December 2026 (try what must be refused, start from the purpose, two at once, limits that add up) and the new text has not been measured yet.

| Tested with | Without | With |
|---|---|---|
| A small, cheap model (30 runs each) | 15 of 30 fully right | **28 of 30** |
| A large model of the same maker (10 runs each) | 10 of 10 | 9 of 10 |
| opencode with a free DeepSeek model | 5 of 14 | 5 of 5 that finished; 10 more ran out of time |

- **It lifts small, cheap models most.** The small model came close to the large one at about a tenth of the price.
- **A strong model gained nothing on these jobs,** and cost more. Keep it for harder work there, and measure.
- **It takes about two to three times as long,** because the agent really looks and tests.
- **Not proven yet:** the opencode result is a good sign, not proof, because most of those runs hit the time limit. Other agents have not been measured. Results from your agent are welcome as an issue.

The name is a name: no skill raises a model's intelligence. It changes what the agent does with what it sees.

## What is inside

| File | Job |
|---|---|
| `skills/200-iq/SKILL.md` | The way of working, about 700 words |
| `skills/200-iq/references/tools.md` | Which tool settles which doubt: running it, web search, documentation server, browser, a second agent |
| `install.sh` | Adds, updates or removes the skill in your agent's instruction file |
| `band/` | The row above the prompt, optional |
| `assets/` | The logo |
| `tests/` | The jobs, and a runner for any agent |

## Test it on your agent

    cd tests
    python3 run.py plain --agent 'your-agent run {prompt}' --only leave,close,inactive
    python3 run.py with --skill --agent 'your-agent run {prompt}' --only leave,close,inactive

Use a sandbox: the agent must be allowed to write files and run commands. It uses your own credit. Changing the skill? Write new jobs first: a skill always looks good on the jobs it was written for.

## Why it is built this way

- Asking a model to reread its own reasoning rarely helps ([Huang et al.](https://arxiv.org/pdf/2310.01798)); checking against something outside does ([CRITIC](https://arxiv.org/pdf/2305.11738)). So every check here touches real data or a real run.
- Skipped, partial or wrong checks are a known group of reasons why agent systems fail ([MAST](https://arxiv.org/pdf/2503.13657)).
- Agents that see a skill in a list often do not open it. So this one goes into the file they always read.

## Licence

[MIT + No Capture (MITNC-1.1)](LICENSE), from [the-shop/mitnc](https://github.com/the-shop/mitnc). SPDX: `LicenseRef-MITNC-1.1`.

Free to use, copy, change, share and sell, for everyone except the "Excluded Parties" the licence describes: certain AI companies that train on public work and then restrict or gate their models. Keep the licence with every copy. It is source-available, not an OSI open source licence.
