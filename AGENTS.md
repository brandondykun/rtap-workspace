# rtap

Umbrella for the full-stack map app. Launch Claude Code from this folder.

## Repos

This folder and each project below is its own git repo. Commit to each repo separately and never stage files from one repo in another.

| Path   | What                                                                           | Instructions                         |
| ------ | ------------------------------------------------------------------------------ | ------------------------------------ |
| `map/` | Expo / React Native mobile app (WatermelonDB local storage, Mapbox)            | `map/AGENTS.md`, `map/.claude/skills` |
| `api/` | Django REST Framework backend, Dockerized, Postgres (managed), on DigitalOcean | `api/AGENTS.md`, `api/.claude/skills`  |
| `web/` | Next.js marketing site (and future web app), deployed on Vercel                | `web/AGENTS.md`                       |
| `.`    | Shared rules, settings and cross-repo docs/plans (`docs/`)                     | this file                            |

## Before working in a repo

Each repo's instructions and skills load the first time a file in it is read. Before starting a task in `map/`, `api/` or `web/`, read a file in that repo (e.g. its `AGENTS.md` / `CLAUDE.md`) so its rules and skills are active.

## Cross-repo rules

- The API contract is owned by `api/`: DRF serializers → OpenAPI schema → generated TypeScript types in `map/`. Never hand-write API types in `map/`.
- A change that spans both repos lands as one commit per repo, backend first.
- Plans that span both repos live in `docs/` here; single-repo plans live in that repo.
