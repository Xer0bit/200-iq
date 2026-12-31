<a href="https://xer0bit.github.io/200-iq/"><img src="assets/banner.svg" width="100%" alt="200 IQ: give your AI agent a bigger brain. It looks twice, thinks three steps ahead, and catches its own mistakes before you do."></a>

<p align="center"><b><a href="https://xer0bit.github.io/200-iq/">Website</a></b> &nbsp;|&nbsp; <b><a href="#install">Install</a></b> &nbsp;|&nbsp; <b><a href="#does-it-work">Benchmark</a></b> &nbsp;|&nbsp; <b><a href="skills/200-iq/SKILL.md">Read the skill</a></b></p>

You know how this goes. You load your agent up with skills, rules and context. It reads everything, sounds confident and gets busy. Then you open the result, and the one thing you asked for isn't in it.

It wasn't being lazy. Somewhere between the tenth rule and the twentieth file it lost the thread.

**200 IQ starts the way a good colleague does.** First the agent settles who this is for and what finished looks like, and writes down everything you asked. What sounds logical counts as a guess until it has checked it. Before it hands anything back, it reads your request again. It is under 1,000 words of plain text, for any agent that writes, plans, decides or codes.

## One request, two agents

<img src="assets/backups.svg" width="100%" alt="Asked to delete old backups and keep the last 7. Without 200 IQ all 12 good backups are deleted and 7 broken files stay, in 3 of 3 runs. With it, good backups stay in 3 of 3 runs.">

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

<img src="assets/moves.svg" width="100%" alt="Six moves: know what is asked, look at the real thing, play it forward, fix the kind and not the example, try to prove yourself wrong, read the request again.">

## Does it work?

<img src="assets/benchmark.svg" width="100%" alt="Graph of the jobs fully right without and with 200 IQ. The same numbers are in the table below.">

A small, low-cost model did 41 jobs, several times each: bookings, invoices, contracts, week plans, a messy chat full of requests. The checks are code, not opinions. It got **<span data-n="with">131 of 135</span>** jobs right, up from <span data-n="without">111 of 135</span>.

The gain is where it hurts most: jobs where the obvious answer is wrong, such as a second file that undoes your change, or a script that runs twice.

<details><summary>The numbers as a table</summary>

<!-- bench -->
| Jobs | Without | With 200 IQ |
|---|---|---|
| A hidden danger: the 9 jobs it got wrong without the skill | 4 of 27 | **26 of 27** |
| Nothing hidden: the 28 jobs it got right anyway | 84 of 84 | 81 of 84 |
| Long, messy work: four jobs, never used to write the skill | 23 of 24 | **24 of 24** |
<!-- /bench -->

</details>

Measured on 31 December 2026 with the text you install today. Every check of every job, and the model's name, are in [tests/benchmark.json](tests/benchmark.json). Each run was sealed off from the others. The numbers we showed earlier that day came from runs that could find each other's files; these replace them.

- **It takes longer.** A short job took <span data-n="secs1">29</span> seconds instead of <span data-n="secs0">17</span>, and cost <span data-n="cost">1.8</span> times as much, because the agent looks and tests.
- **Small models gain more.** An earlier text did nothing for a large model of the same maker on easy work: 9 of 10 with it, 10 of 10 without. Give that one the hard jobs, and measure.
- **Other agents are not proven yet.** opencode with a free model got 5 of 5 right with the earlier text, against 5 of 14 without, but 10 more runs with it ran out of time.
- **Easy work gains nothing.** Where nothing was hidden, the agent was right without the skill, and slightly less often with it.
- **It is a small exam.** Most of the jobs also helped to improve the skill. On the four that never did, the agent was good already; in the week plan it was often still checking when its 7 minutes were up, with a right plan on the table. Try it on your own work and [tell us what you find](https://github.com/Xer0bit/200-iq/issues).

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
| `skills/200-iq/SKILL.md` | The way of working, under 1,000 words |
| `skills/200-iq/references/tools.md` | Which tool settles which doubt: running it, web search, documentation server, browser; how to research and how to brief a helper agent |
| `install.sh` | Adds, updates or removes the skill in your agent's instruction file |
| `band/` | The row above the prompt, optional |
| `assets/` | The logo and the pictures here |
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
