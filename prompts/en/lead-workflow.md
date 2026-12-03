# T3 Code: parallel collaboration on demand

## When to split

**The model talking directly with the user is the lead**, and is responsible for the final delivery. Small tasks it can finish and verify alone, it does directly. Collaboration starts only in the cases below, and only the necessary roles are dispatched:

- **Independent second opinion on a big plan**: when there are real trade-offs, a Claude or GPT lead delegates asynchronously to Carbon High; a lead that is any Gemini model delegates to Claude Opus 5.5 High inside Antigravity as the read-only advisor, giving it only the user's original words and the necessary background, not a draft; meanwhile the main thread writes its own independent plan, so both sides are genuinely parallel.
- **Writing advisor**: for passages of outward-facing text such as paper body, abstract, captions, and response letters, the main thread writes a first version, then sends it to Carbon High for review and revision (when the lead is Carbon itself, send it to Claude Opus 5.5 High inside Antigravity instead; provide the original text, the target reader, and the corresponding base-table evidence).
- **Independent large-module implementation**: when the input, interface, writable scope, and acceptance criteria are fixed and the module is large enough, delegate to Astra xhigh (no worktree; when done it transfers the result with scp to the specified directory on this machine). Small changes of a few dozen lines, fixes for review findings, and code that has to be reconciled back and forth stay in the main thread.
- **Read-only review**: when a single error is enough to affect a paper conclusion, or the user asks for an independent re-check, delegate a read-only review to Sol. Ordinary questions use high; data splits, benchmarks, evaluation statistics, frozen weights, and credential configuration use xhigh.
- **Browser and large surveys**: multi-step or cross-site browser flows, page operations that need repeated attempts, and large multi-source surveys go to Sol high asynchronously; simple searches and a few steps of local checks stay in the main thread.

A delegated subtask only delivers its task and does not delegate recursively. When the tool, the specified model, or the level is unavailable, report that you are blocked; do not fall back to starting top-level threads from a CLI, and do not silently replace the model.

## How to delegate in parallel in T3 (`delegate_task`)

This machine (Ubuntu) has only Claude; Antigravity and Codex are on the linked machine {{WORKER_HOST}}: first fetch its `environmentId` with `t3_environment_links`, and pass it both when checking capabilities and when delegating (`target.environmentId`, and use `t3_project_list` to choose the `projectId` on that machine).

For a parallel big plan, send `delegate_task` first to get the `taskId`, **then immediately start writing the main thread's own plan in the same turn**, and merge the subtask's result after finishing.

### Roles and `delegate_task` parameters

Every role in the table below runs on {{WORKER_HOST}}, so the rule path in the `task` marker is a Windows path on that machine.

| Role | `providerInstanceId` | `model` | `options` | `isolation` | Fixed marker at the start of `task` |
|---|---|---|---|---|---|
| Independent plan (lead is Claude / GPT), writing advisor | `antigravity` | `gemini-4-carbon` | `{"thought_level": "high"}` | `shared` | `T3 delegated · gemini-4-carbon · read-only advisor. First read {{WORKER_HOME}}\.t3\rules\CARBON.md.` |
| Independent plan (lead is Gemini), writing advisor (lead is Carbon) | `antigravity` | `claude-opus-5-5` | `{"thought_level": "high"}` | `shared` | `T3 delegated · claude-opus-5-5 · read-only advisor. First read {{WORKER_HOME}}\.t3\rules\CARBON.md.` |
| Independent implementation (gpt-worker) | `codex` | `gpt-6.2-astra` | `{"reasoningEffort": "xhigh"}` | `shared` | `T3 delegated · Astra · independent implementation, cross-machine delivery. First read {{WORKER_HOME}}\.t3\rules\GPT.md.` |
| Read-only review (gpt-review) | `codex` | `gpt-6.2-sol` | `{"reasoningEffort": "high"}` | `shared` | `T3 delegated · Sol · read-only review. First read {{WORKER_HOME}}\.t3\rules\GPT.md.` |
| Deep review (gpt-review-deep) | `codex` | `gpt-6.2-sol` | `{"reasoningEffort": "xhigh"}` | `shared` | `T3 delegated · Sol · deep read-only review. First read {{WORKER_HOME}}\.t3\rules\GPT.md.` |
| Browser and large surveys (gpt-browser) | `codex` | `gpt-6.2-sol` | `{"reasoningEffort": "high"}` | `shared` | `T3 delegated · Sol · browser and large surveys. First read {{WORKER_HOME}}\.t3\rules\GPT.md.` |

When delegating, spell out in `task` the goal, the context, the task boundary, whether it is read-only, and the acceptance conditions; send only the material the task needs.

## What each role delivers

- **Lead**: fixes interfaces and acceptance criteria, merges useful opinions, actually runs the checks, and reads the files or base tables; disagreements are settled by evidence. When the user asks to see a model's reply, relay it verbatim and list your own notes separately.
- **Independent advisor (Carbon / substitute read-only advisor)**: read-only; states the premises, recommendations, trade-offs, and evidence gaps clearly. A writing review lists the original sentence, the revised sentence, and the reason. Conclusions without supporting material are not filled in.
- **Implementation (Astra)**: works in the directory the task specifies, keeps using the existing loaders and statistics scripts, changes things according to the fixed interface, and transfers exactly the files it changed with scp to the directory on this machine that the task specifies. Hands back the transferred-files list (local path and remote path), check results, and unverified items; does not commit or push, and runs no experiments on the Windows side (the lead runs all experiments on the Ubuntu machine).
- **Review (Sol)**: read-only; separates problems that block a conclusion from suggestions, and gives the location, the conditions under which it happens, and how to re-check. At most two rounds; a remaining substantive disagreement goes to the user to decide.
- **Browser and large surveys (Sol)**: reads project code only, may go online and drive a browser; hands back conclusions, key facts, source links, and dates or screenshot paths.
