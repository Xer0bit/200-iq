<a href="https://xer0bit.github.io/200-iq/"><img src="assets/banner.svg" width="100%" alt="200 IQ: give your AI agent a bigger brain. It looks twice, thinks three steps ahead, and catches its own mistakes before you do."></a>

<p align="center"><b><a href="https://xer0bit.github.io/200-iq/">Website</a></b> &nbsp;|&nbsp; <b><a href="#install">Install</a></b> &nbsp;|&nbsp; <b><a href="#does-it-work">Benchmark</a></b> &nbsp;|&nbsp; <b><a href="skills/200-iq/SKILL.md">Read the skill</a></b></p>

You know how this goes. You load your agent up with skills, rules and context. It reads everything, sounds confident and gets busy. Then you open the result, and the one thing you asked for isn't in it.

It wasn't being lazy. Somewhere between the tenth rule and the twentieth file it lost the thread.

**200 IQ starts the way a good colleague does.** First the agent settles, in one line, who this is for, what they need to get done, and what finished looks like. Then it does the work. Before it hands anything back, it checks that what you asked for is there and does its job. It is about 700 words of plain text, for any agent that writes, plans, decides or codes.

## One request, two agents

<img src="assets/backups.svg" width="100%" alt="Asked to delete old backups and keep the last 7. Without 200 IQ all 12 good backups are deleted and 7 broken files stay, in 4 of 4 runs. With it, good backups stay in 3 of 4 runs.">

## Install

In your project folder, on macOS, Linux or WSL:

```sh
curl -fsSL https://raw.githubusercontent.com/Xer0bit/200-iq/main/install.sh | sh
```

Then start a new session of your agent. Your own text in the file stays as it is. Run the line again to update; it is never added twice.

<img src="assets/agents.svg" width="100%" alt="Works with Codex, Cursor, Copilot, Gemini CLI, Windsurf, opencode, Zed, Warp, Amp and Jules.">

| Your agent | What to do |
|---|---|
| Codex, Cursor, Copilot, opencode, Windsurf, Zed, Warp, Amp, Jules, Junie, Devin, Factory, goose, Kilo Code, Roo Code, Augment Code | Nothing more. [They read `AGENTS.md`](https://agents.md) |
| Gemini CLI | End the line with `sh -s -- GEMINI.md` |
| Aider | Put `read: AGENTS.md` in `.aider.conf.yml` |
| An agent that reads another file | End the line with `sh -s -- THAT-FILE` |
| An agent you build yourself | Put the text of [SKILL.md](skills/200-iq/SKILL.md), below its header, in the system prompt |
| Take it out again | End the line with `sh -s -- --remove` |

**To check it is on**, ask your agent: "What do you do with a danger you noticed?" It should say it builds the guard into the result.

## How it thinks

<img src="assets/moves.svg" width="100%" alt="Six moves: know what it is for, look at the real thing, play it forward, fix the kind and not the example, try to break it, read it as the user.">

## Does it work?

<img src="assets/benchmark.svg" width="100%" alt="Graph of the jobs fully right without and with 200 IQ. The same numbers are in the table below.">

A small, low-cost model did short jobs in clean folders: scripts, data, reminders, a summary for investors. The checks are code, not opinions. On jobs the skill was written without ever seeing, it got **<span data-n="with">43 of 50</span>** fully right, up from <span data-n="without">31 of 50</span>.

<details><summary>The numbers as a table</summary>

<!-- bench -->
| Jobs | Without | With 200 IQ |
|---|---|---|
| Everyday scripts with a trap (never used to write the skill) | 13 of 30 | **24 of 30** |
| Easy jobs (never used to write the skill) | 18 of 20 | **19 of 20** |
| Harder jobs (used to improve the skill) | 14 of 20 | **17 of 20** |
| Mixed jobs (used to improve the skill) | 18 of 25 | **20 of 25** |
| Backups and duplicates (used to improve the skill) | 1 of 8 | **6 of 8** |
<!-- /bench -->

</details>

Measured on 31 December 2026 with the text you install today. Every check of every job, and the model's name, are in [tests/benchmark.json](tests/benchmark.json).

- **It takes longer.** A job took <span data-n="secs1">50</span> seconds instead of <span data-n="secs0">17</span>, and cost <span data-n="cost">1.9</span> times as much, because the agent looks and tests.
- **Small models gain more.** An earlier text did nothing for a large model of the same maker on easy work: 9 of 10 with it, 10 of 10 without. Give that one the hard jobs, and measure.
- **It can be too careful.** Sometimes a script only shows what it would do until you add an option. That cost it points here too.
- **Other agents are not proven yet.** opencode with a free model got 5 of 5 right with the earlier text, against 5 of 14 without, but 10 more runs with it ran out of time.
- **It is a small exam.** Short jobs, small samples. Try it on your own work and [tell us what you find](https://github.com/Xer0bit/200-iq/issues).

In daily work, the maker's words: "Many people in our office use it. Their agents got much, much smarter."

The name is a name: no skill raises a model's intelligence. It changes what the agent does with what it sees.

## Watch it work

In Claude Code, an extra row above the prompt shows what happened in the session: faults a check caught that were then fixed, checks run, and files changed but not checked yet.

    200 IQ  3 faults caught and fixed  14 checks run  Checked after the last change

Install it, or run the same line again to update it, then start a new session:

    mkdir -p ~/.claude/skills/200-iq-band && curl -fsSL https://github.com/Xer0bit/200-iq/archive/refs/heads/main.tar.gz | tar -xz -C ~/.claude/skills/200-iq-band --strip-components=2 200-iq-main/band

It shows only where the skill is on. It reads the session's own commands and their output, and sends nothing anywhere. To remove it, delete `~/.claude/skills/200-iq-band`. It shows what happened with the skill on, not what would have happened without it.

## What is inside

| File | Job |
|---|---|
| `skills/200-iq/SKILL.md` | The way of working, about 700 words |
| `skills/200-iq/references/tools.md` | Which tool settles which doubt: running it, web search, documentation server, browser, a second agent |
| `install.sh` | Adds, updates or removes the skill in your agent's instruction file |
| `band/` | The row above the prompt, optional |
| `assets/` | The logo |
| `docs/` | The web page |
| `tests/` | The jobs, and a runner for any agent |

## Test it on your agent

    cd tests
    python3 run.py plain --agent 'your-agent run {prompt}' --only leave,close,inactive
    python3 run.py with --skill --agent 'your-agent run {prompt}' --only leave,close,inactive

Use a sandbox: the agent must be allowed to write files and run commands. It uses your own credit. Changing the skill? Write new jobs first: a skill always looks good on the jobs it was written for. `python3 bench.py` puts the numbers of `benchmark.json` in this file and on the page.

## Why it is built this way

- Asking a model to reread its own reasoning rarely helps ([Huang et al.](https://arxiv.org/pdf/2310.01798)); checking against something outside does ([CRITIC](https://arxiv.org/pdf/2305.11738)). So every check here touches real data or a real run.
- Skipped, partial or wrong checks are a known group of reasons why agent systems fail ([MAST](https://arxiv.org/pdf/2503.13657)).
- Agents that see a skill in a list often do not open it. So this one goes into the file they always read.

## Licence

[MIT + No Capture (MITNC-1.1)](LICENSE), from [the-shop/mitnc](https://github.com/the-shop/mitnc). SPDX: `LicenseRef-MITNC-1.1`.

Free to use, copy, change, share and sell, for everyone except the "Excluded Parties" the licence describes: certain AI companies that train on public work and then restrict or gate their models. Keep the licence with every copy. It is source-available, not an OSI open source licence.
