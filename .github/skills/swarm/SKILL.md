---
name: swarm
description: "Fan out N parallel workers, drain them, and return one report. Use for /swarm, 'swarm this', or parallel coverage, races, gauntlets, and exploration."
disable-model-invocation: true
---

# Swarm

## Start

Open a todolist with one entry per phase before launching anything.

1. Frame
2. Fan out
3. Aggregate
4. Report

## Phase A: Frame

1. State the done predicate and the artifact or report the swarm must return.
2. Choose the shape. Partition into slices, race N workers on identical briefs, or mix both. For a race or mixed shape, declare `first pass`, `rank all`, or `best-of` before spawning.
3. Pick the worker agent from the `swarm workers` line in the pstack model roles file (`.github/pstack-models.md` in the project, else `~/.copilot/pstack-models.md`). If the file or that line is missing, use `pstack-worker`. For `auto` or `inherit-parent`, start plain subagents so the workers run on the parent model. If the worker agent's delegation fails because its model is unavailable, use `pstack-worker`, then a plain subagent, and say so. For a model race, name each arm's agent up front. Reasoning effort comes from the agent file, per the Subagents section of the **poteto-mode** skill.
4. Give each worker its own writable output when it writes. When workers verify or measure commits, each brief names the exact SHAs. A measurement brief also names the method (sample count, what one sample is, order). The worker records both in its result.

## Phase B: Fan out

Ask for all N workers as independent subagents in one message, each on the step 3 agent, or a plain subagent for `auto` or `inherit-parent`. Workers run locally. When workers write, give each its own git worktree and name it in the brief. If the host rejects a delegation for a concurrency limit, run the rest in batches and say so.

When a worker must start from a non-default pushed branch, tell it to check that branch out in its worktree first.

Every brief stands alone. Include the goal, scope, exact slice or race arm, how to verify, and what to report. Reports use `PASS`, `ISSUES`, or `BLOCKED` with evidence. A worker that can prove a defect reports `ISSUES` and lists every issue it can prove, not only the first.

If a worker drops out, proceed with N-1 and note it.

## Phase C: Aggregate

Read the terminal results. Drop a result that does not record the SHAs and method its brief names, and respawn that worker once. After a second miss, record a gap. A gap does not count as a pass. For coverage, every required slice needs a result. For a race, apply the selection rule declared up front. Use first pass, rank all, or best-of. Do not paste raw worker dumps.

## Phase D: Report

Return one consolidated in-chat report with a result table, issue one-liners, gaps or dropouts, and the race rule when used.
