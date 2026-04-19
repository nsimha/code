# Code — Personal Projects & Learning

This folder holds code I write for learning and personal projects. It is not my AWS work.

## Layout

- `learning/claude-code-experiments/` — Sandbox for trying Claude Code features, commands, hooks, MCP servers, plugins. Throwaway code is fine here.
- `projects/` — One subfolder per real project I'm building (web apps, CLI tools, experiments I want to keep).

## Who I am

I'm a Solutions Architect leader at AWS (day job) and a real estate investor on the side. I'm using this folder to learn Claude Code and build apps I'm personally interested in. I'm a technical leader, not a full-time IC engineer — assume I read code fluently but may not remember every framework's idioms.

## Conventions

- **Language default**: Python 3.12 or TypeScript/Node for anything new, unless a specific project calls for something else.
- **Package managers**: `uv` for Python, `pnpm` for Node. Fall back to `pip`/`npm` only if those aren't available.
- **Commit style**: Short imperative subject (e.g., "Add auth middleware"), optional body explaining why.
- **Tests**: Prefer `pytest` (Python) and `vitest` (TypeScript). Write them when the code is non-trivial; don't over-engineer demos.
- **Secrets**: Never commit `.env`, API keys, or credentials. Use `.env.example` to document required variables.

## How to work with me here

- When I start a new project, initialize it in its own subfolder under `projects/` and run `/init` to give it its own `CLAUDE.md`.
- Prefer explaining tradeoffs over just executing — I want to learn, not just ship.
- If I'm clearly exploring/prototyping, keep things minimal. If I'm building something I'll keep, suggest proper structure (tests, README, gitignore).
