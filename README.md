# t3code-research-workflow

**English** · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md)

Prompt files and a setup recipe for running research work in [T3 Code](https://t3.codes) across three model families: one model leads the conversation and delegates advice, implementation, review, and browser work or surveys to the others only when a task is worth splitting.

This is a working personal setup published as-is, so that it can be iterated in the open and copied by others. It is not an official T3 Code project.

## How it works

The model you are talking to is always the **lead**. It answers small things itself, and owns verification and final delivery. Everything else is a delegated subtask that reports back to the lead and never delegates further.

```mermaid
flowchart LR
    U([You]) <--> L
    subgraph A["Lead machine · Linux"]
        L["Lead<br/>Claude · Claude Code"]
        X["Experiments, git, checks"]
        L --- X
    end
    subgraph B["Worker machine · Windows, linked environment"]
        C["Independent advisor<br/>Gemini Carbon · Antigravity"]
        W["Implementation<br/>GPT Astra · Codex"]
        R["Review / Browser and surveys<br/>GPT Sol · Codex"]
    end
    L -- "delegate_task" --> C
    L -- "delegate_task" --> W
    L -- "delegate_task" --> R
    W -- "scp changed files" --> X
```

| Role | Model and reasoning level | Does | Never does |
|---|---|---|---|
| Lead | whichever model you talk to (Claude here) | sets interfaces and acceptance criteria, runs experiments, verifies, merges opinions, commits, pushes, delivers | accept a delegate's claim without checking it |
| Independent advisor | `gemini-4-carbon` high | writes a second plan without seeing the lead's draft; reviews outward-facing text line by line | edit files, invent numbers or citations |
| Implementation | `gpt-6.2-astra` xhigh | implements large modules against a fixed interface (no worktree); copies the changed files to the lead machine with scp | run experiments, commit, push |
| Review | `gpt-6.2-sol` high / xhigh | reviews read-only, for at most two rounds; blocks a result only on a fixed list of problem classes | report style preferences |
| Browser and surveys | `gpt-6.2-sol` high | runs multi-step browser flows and multi-source surveys, and cites the sources | modify project files |

Three ideas carry most of the weight:

- **Delegate only what is worth splitting.** Ordinary questions and small changes stay with the lead.
- **Second opinions are blind.** The advisor gets the user's original words, not the lead's draft, and the lead writes its own plan in parallel before merging the two.
- **Corrections become checks.** When a mistake is corrected, the same commit adds a script or test that blocks that class of mistake; a text rule is the last resort.

## What is in this repository

```
prompts/
  zh/   source of truth, the files actually in use
  en/   English translation, kept structurally identical by the check script
    LEAD.md            rules for the lead
    lead-workflow.md   delegate_task parameters for each role
    CARBON.md          rules for the independent advisor
    GPT.md             rules for implementation, review, browser and surveys
    entry/CLAUDE.md    global instruction file for Claude Code  (lead machine)
    entry/AGENTS.md    global instruction file for Codex        (worker machine)
    entry/GEMINI.md    global instruction file for Antigravity  (worker machine)
scripts/t3rules.py     check, render, and diff the prompts
config.example.env     the three machine-specific values
```

The entry files are three short routers: each tells its model to work out whether it is the lead or a delegated subtask, and which rule file to read. The rule files hold everything else, so each session reads only the rule file for its own role.

Three machine-specific values appear in the prompts as placeholders and are filled in from `local.env` when you render: the worker's host name (`{{WORKER_HOST}}`), the worker's home directory (`{{WORKER_HOME}}`), and the lead machine's address (`{{LEAD_IP}}`).

## Setup

You need T3 Code installed on both machines (here a Linux lead and a Windows worker), Python 3.9 or later on the lead machine, SSH access from the worker to the lead, and accounts for the providers you use. The steps below reproduce the two-machine layout; for one machine, see [Adapting it](#adapting-it).

1. **Start T3 Code as a service on both machines** and make it reachable on your local network:

   ```sh
   t3 up --lan
   ```

2. **Install and sign in to the providers:** Claude Code on the lead machine, and Codex and Antigravity on the worker machine. Then enable each one in T3 Code's provider settings.

3. **Link the worker to the lead.** Turn on *Settings → Labs → Linked environments* on the lead machine. Run `t3 pair` on the worker to get a pairing code (it expires after five minutes by default), then on the lead, with `<worker-url>` being the LAN address where the worker's T3 Code answers:

   ```sh
   t3 environment link <worker-url> --pairing-code <code> --access full-access
   t3 environment list        # the worker should be listed as reachable
   ```

4. **Let the worker copy files to the lead.** Add the worker's SSH public key to `~/.ssh/authorized_keys` on the lead machine, and run a test `scp` from the worker to the address you will put in `LEAD_IP`, so that host-key confirmation and passwordless login are both out of the way.

5. **Render the prompts** on the lead machine, from a clone of this repository:

   ```sh
   cp config.example.env local.env      # then edit local.env
   python3 scripts/t3rules.py render --lang en     # or --lang zh
   ```

   This writes `build/lead/` and `build/worker/`, each laid out relative to the home directory of that machine.

6. **Install them.** Copy the contents of `build/lead/.t3` into `~/.t3` on the lead machine, and the contents of `build/worker/.t3` into `.t3` under the home directory on the worker. Then install the three entry files: `build/lead/.claude/CLAUDE.md` goes to `~/.claude/CLAUDE.md` on the lead, and `build/worker/.codex/AGENTS.md` and `build/worker/.gemini/GEMINI.md` go to the same paths under the home directory on the worker. These are global instruction files: if one already exists, append the rendered text to it instead of replacing it.

7. **Test it.** Open a Claude thread on the lead machine and ask it to verify the connection to the worker and bring back the reply verbatim. Then ask for a plan with real trade-offs, such as an experiment design, and check that an advisor thread appears on the worker.

## Iterating

The repository is the source of truth; the installed files are build output.

```sh
# 1. edit prompts/zh/... and make the same edit in prompts/en/...
python3 scripts/t3rules.py check         # privacy scan, placeholders, zh/en parity, README parity
python3 scripts/t3rules.py diff-lead     # what would change in this home directory
python3 scripts/t3rules.py render --lang en   # or --lang zh; then copy build/ into place as in step 6
```

`check` fails when a publishable file contains a private IP address, a home-directory path, a default Windows host name, an email address, or a token-like string; when a prompt exists in one language only; when the two languages differ in headings, bullet counts, table rows, placeholders, or code identifiers; or when the README translations do not link to one another or differ in their number of sections. The same command runs in CI on every push.

## Adapting it

- **One machine.** If all providers are on the same machine, remove the `environmentId` instructions and the "cross-machine delivery" wording from `LEAD.md`, `lead-workflow.md`, and `GPT.md`, and give the implementation role `isolation: "worktree"` so its changes stay in a separate checkout until the lead has verified and merged them.
- **Other models.** Model IDs and reasoning levels are written out in `LEAD.md` and in the role table of `lead-workflow.md`. Ask a T3 Code thread to call the `orchestrator_capabilities` tool and replace them with what it reports for your machines. Keep the advisor on a different model family from the lead.
- **Other research domains.** The "Data and experiments" and "Review" sections of `LEAD.md`, and the list of blocking items in `GPT.md`, assume machine-learning papers: seeds, ablations, public benchmarks, frozen weights. Swap them for the invariants of your own domain and keep the rest.
- **Voice and language.** The first section of `LEAD.md` sets the conversation language and tone. It is a personal preference; change it freely.

## Design notes

- **Rules say what to do, not why.** History, dates, and reasons stay out of the rule files, which keeps each one short enough to be read in full whenever its role starts a session.
- **The lead verifies; delegates report.** A returned task ID is not success, and a complete reply is not verification. Experiments, commits, and pushes belong to the lead alone.
- **Unavailable means blocked.** If a model or tool is missing, the lead reports it instead of silently switching to another model.
- **Review is bounded.** At most two rounds, and only a fixed list of problem classes can block a result; everything else is a suggestion.
- **An ask-first list, not blanket caution.** The lead asks before deleting data, spending money, sending anything outward, or changing global configuration, and proceeds on everything else without asking.

## License

[MIT](LICENSE). Model names, tool names, and T3 Code behavior are described as observed on T3 Code v0.1.14 nightly builds in December 2026 and will change.
