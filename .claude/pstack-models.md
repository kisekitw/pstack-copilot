# pstack model roles (Claude Code). One line per role. Delete a line to fall back to the skill default.
# Values are subagent names, or inherit-parent / auto (the built-in general-purpose subagent on the parent model).
# A subagent's model and effort live in its own .claude/agents file. /setup-pstack sets them.
# Claude Code runs only Claude models. Seats differ by family (opus, sonnet, haiku), not by vendor.
# defaults: claude-1
# budget: unset
feature, refactoring: poteto-agent
bug-fix: poteto-agent
perf-issue: poteto-agent
hillclimb: poteto-agent
judgment and prose: poteto-agent
arena runners: pstack-seat-a, pstack-seat-b, pstack-seat-c
arena cross-judge pool: pstack-seat-b, pstack-seat-c
swarm workers: pstack-worker
interrogate reviewers: pstack-seat-a, pstack-seat-b, pstack-seat-c
