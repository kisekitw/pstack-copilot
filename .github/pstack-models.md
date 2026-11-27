# pstack model roles (VS Code Copilot). One line per role. Delete a line to fall back to the skill default.
# Values are custom agent names, or inherit-parent / auto (a plain subagent on the chat's model).
# A custom agent's model and reasoning effort live in its own .agent.md file. /setup-pstack sets them.
# defaults: copilot-1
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
