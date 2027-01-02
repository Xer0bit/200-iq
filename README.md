<a href="https://xer0bit.github.io/200-iq/"><img src="assets/banner.svg" width="100%" alt="200 IQ: give your AI agent a bigger brain. It looks twice, thinks three steps ahead, and catches its own mistakes before you do."></a>

<p align="center"><b><a href="https://xer0bit.github.io/200-iq/">Website</a></b> &nbsp;|&nbsp; <b><a href="#install">Install</a></b> &nbsp;|&nbsp; <b><a href="#does-it-work">Benchmark</a></b> &nbsp;|&nbsp; <b><a href="skills/200-iq/SKILL.md">Read the skill</a></b></p>

You know how this goes. You load your agent up with skills, rules and context. It reads everything, sounds confident and gets busy. Then you open the result, and the one thing you asked for isn't in it.

It wasn't being lazy. Somewhere between the tenth rule and the twentieth file it lost the thread.

**200 IQ starts the way a good colleague does.** First the agent settles who this is for and what finished looks like, and writes down everything you asked. What sounds logical, and what it remembers, counts as a guess until it has checked it. Before it hands anything back, it reads your request again. It is about 2,500 words of plain text, for any agent that writes, plans, decides or codes.

## Same task, two ways of thinking

<a href="https://xer0bit.github.io/200-iq/#demo"><img src="assets/demo.svg" width="100%" alt="A moving picture. Two agents get the same coding task: bring a checkout up to date with the EU rules for import charges. Without 200 IQ it writes the rule from memory and charges 3 euros. With 200 IQ it searches, sees that pages disagree, checks the regulation and charges 5 euros, which is right."></a>

Two real recordings of the same small model, the first take of each. It does not always go this well: with the skill it got this task fully right in <span data-n="demo1">5 of 18</span> runs, without it in <span data-n="demo0">0 of 8</span>. A larger model managed it without the skill. [Read both recordings](tests/demo-recording.md), or [play them on the page](https://xer0bit.github.io/200-iq/#demo).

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

## The full setup (new, in testing)

The skill above is one text, loaded every time. The setup in [`kit/`](kit/) prepares the agent itself: a short core that is always loaded, longer files read only when a job needs them, and checks written in code.

```sh
git clone https://github.com/Xer0bit/200-iq.git
python3 200-iq/kit/ready.py ~/my-project            # only looks: which agents and tools are there
python3 200-iq/kit/ready.py ~/my-project --apply    # adds it to that project
python3 200-iq/kit/ready.py ~/my-project --remove   # takes it out; your own text and settings stay
```

**Agents setting this up for somebody:** `--apply` prints what to ask the user: Jev, and each tool that is missing. Put it to them in one short list, keep each answer with `python3 .200iq/needs.py yes|no NAME`, and do not choose for them.

| What you get | How it works | Agent |
|---|---|---|
| **Agree before making** | Nothing new is created until the agent has shown what "done" means, what it needs from you, and you have answered. Say "just build it" to skip. | Claude Code |
| **Real pictures** | Drawing real things out of shapes is blocked, unless you ask for a drawing, icon or chart. | Claude Code |
| **Safety** | `sudo`, system installs and scripts piped from the internet are blocked. Deleting outside the project, force pushing and global installs ask you first. `--sandbox` also turns on Claude Code's own sandbox. | Claude Code |
| **Budget** | At most 3 helpers, 20 searches or pages and 3 runs of one command per request. Change it in `.200iq/limits.json`. | Claude Code |
| **Research first** | A new file that depends on outside facts waits until something was searched. | Claude Code |
| **Look before "done"** | The agent is sent back once if it changed code or a page and never ran or looked at it. | Claude Code |
| **A brain per project** | Lessons are kept in `.200iq/brain.json`, shown again next session, never passwords, and kept when you remove the setup. | Both (OpenCode reads it when told) |
| **Right tool for the job** | It is told to find a good free tool, ask you once, install it itself without `sudo`, and try it. | Both |
| **Asks what it needs** | At setup, and at the start of a session while something is open, you are asked once about Jev and each missing tool. Your answers are kept in the skill's own config, so a new project does not ask again; an answer given in one project wins there. Ask again: `python3 .200iq/needs.py again`. | Both (OpenCode when told) |
| **Optional second opinion** | Say yes and it asks [Jev](https://docs.typesafe.ai) before deleting, sending or paying. It needs your own key: run `python3 .200iq/needs.py key` in your terminal and paste it there, hidden, never in the chat. It is kept in `~/.config/200-iq/config.json`, outside every project, readable only by you (`TYPESAFE_API_KEY` still works and wins), and it sends the planned action and your request to TypeSafe. Off until you say yes. | Both |

**What has been tested.** The checks have code tests, including cases that must not trigger. Live runs saw an agent ask before making a poster, be refused a system install, and be held to three helpers. An early version got 21 of 21 questions about the user's own files right against 14 of 21 without; the setup has changed a lot since and that has **not** been measured again. It uses more tokens than the agent alone. The checks are keyword and log rules, so they can miss things or stop something harmless. OpenCode gets the text only. It needs `python3` and a Mac or Linux.

## How it thinks

<img src="assets/moves.svg" width="100%" alt="Six moves: know what is asked, look at the real thing, play it forward, fix the kind and not the example, try to prove yourself wrong, read the request again.">

## Does it work?

<!-- models -->
| Model, in Claude Code | Without | With 200 IQ |
|---|---|---|
| Claude Haiku 5.5 | 30 of 40 | **38 of 40** |
| Claude Sonnet 5.6 | 14 of 16 | **16 of 16** |

Eight everyday jobs, measured 1 January 2027 on the version before the latest ([commit bc94c1b](https://github.com/Xer0bit/200-iq/commit/bc94c1b)); what was added to the text since is not measured. Five of them were used while writing it. Real answers side by side are on [the page](https://xer0bit.github.io/200-iq/#benchmark).

**Which setup?** Haiku 5.5 for everyday work; Sonnet 5.6 where a mistake is costly (only two runs of each job). Other agents are not ranked yet: OpenCode's free models hit their usage limit.
<!-- /models -->

### The longer exam, on the earlier text

<img src="assets/benchmark.svg" width="100%" alt="Graph of the jobs fully right without and with 200 IQ. The same numbers are in the table below.">

A small, low-cost model did <span data-n="jobs">55</span> jobs, <span data-n="runs">1,140</span> runs in all: bookings, invoices, payroll, contracts, a messy chat full of requests. A job counts only when every check passes, and the checks are code, not opinions. It got **<span data-n="with">95%</span>** right, up from <span data-n="without">77%</span>.

The gain is where it hurts most: jobs where the obvious answer is wrong, such as a second file that undoes your change, or a script that runs twice.

<details><summary>The numbers as a table</summary>

<!-- bench -->
| Jobs | Without | With 200 IQ |
|---|---|---|
| The obvious answer is wrong: 11 jobs it mostly got wrong without the skill | 7 of 116 | **117 of 142** |
| Nothing hidden: 44 jobs it mostly got right anyway | 421 of 442 | **435 of 440** |
| New to the skill: 10 of these jobs, never used to write it | 86 of 100 | **100 of 100** |
<!-- /bench -->

</details>

Measured on 31 December 2026 with the earlier, shorter text ([commit 3ed1a0f](https://github.com/Xer0bit/200-iq/commit/3ed1a0f)). The text you install today adds steps for research, screens and planning, and has **not** had this full exam yet. Every job, and the model's name, are in [tests/benchmark.json](tests/benchmark.json). Each run was sealed off from the others. All sealed runs of this text are counted, none left out. Earlier versions of this page showed three runs for each job, which is too few: some of those numbers were luck.

- **It takes longer.** A short job took <span data-n="secs1">28</span> seconds instead of <span data-n="secs0">16</span>, and cost <span data-n="cost">1.9</span> times as much, because the agent looks and tests.
- **Small models gain more.** An earlier text did nothing for a large model of the same maker on easy work: 9 of 10 with it, 10 of 10 without. Give that one the hard jobs, and measure.
- **Other agents are not proven yet.** opencode with a free model got 5 of 5 right with the earlier text, against 5 of 14 without, but 10 more runs with it ran out of time.
- **Easy work gains little.** Where nothing was hidden, the agent was mostly right without the skill.
- **Its weak spots:** new rules (<span data-n="demo1">5 of 18</span> runs right on the task above, because it does not always find the newest one) and the backups with broken files in them (<span data-n="backup1">12 of 18</span>: it nearly always sees the problem, but sometimes only warns about it).
- **It is our own exam.** Short jobs, written by us, on one model. Ten of them were never used to write the skill. Try it on your own work and [tell us what you find](https://github.com/Xer0bit/200-iq/issues).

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
| `kit/` | The full setup: installer, brain, checks, and the files read on demand. Tests: `cd kit && python3 test_kit.py` |
| `skills/200-iq/SKILL.md` | The way of working, about 2,500 words |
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
