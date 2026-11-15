# RTAP workspace

The top-level workspace for **RTAP** (Realtime Team Awareness Platform), an offline-first tactical map for iPhone
([App Store](https://apps.apple.com/app/id6834856833)). Each part of the project is its own repository. This one ties
them together: it holds the shared instructions, editor and agent settings, and the plans that span more than one
repo.

> Training and simulation only. RTAP is not for real-world military use or targeting.

## The repositories

| Folder | Repository | What it is |
| --- | --- | --- |
| `map/` | [rtap-app](https://github.com/brandondykun/rtap-app) | The iPhone app: Expo / React Native, Mapbox, offline-first storage |
| `web/` | [rtap-website](https://github.com/brandondykun/rtap-website) | The marketing site: Next.js on Vercel |
| `api/` | [rtap-api](https://github.com/brandondykun/rtap-api) | The backend for accounts and future sync: Django REST Framework on DigitalOcean |
| `.` | rtap-workspace (this repo) | Shared rules, settings and cross-repo plans |

Each repo's own README covers how to run, test and deploy it.

## Setting up

Clone this repo, then clone each project into its folder. The folders are git-ignored here, so every project keeps
its own history.

```bash
git clone https://github.com/brandondykun/rtap-workspace.git rtap
cd rtap
git clone https://github.com/brandondykun/rtap-app.git map
git clone https://github.com/brandondykun/rtap-website.git web
git clone https://github.com/brandondykun/rtap-api.git api
```

## What's in here

```
AGENTS.md              Shared rules for working across the repos (CLAUDE.md points to it)
.claude/settings.json  Shared Claude Code settings
docs/superpowers/
├── specs/             Designs that span more than one repo
└── plans/             Step-by-step plans for carrying those designs out
```

Plans that touch only one repo live in that repo instead.

## Working across the repos

- **Open the workspace, not a single repo,** when a change touches more than one project. Each repo's own `AGENTS.md`
  adds its specific rules.
- **Commit to each repo separately.** Never stage files from one repo in another.
- **The API owns the contract.** The API's serializers produce its OpenAPI schema, and the app's TypeScript types are
  generated from that schema, never written by hand.
- **Backend first.** A change that spans the API and the app lands as one commit in each, the API's first.

## License

Copyright © 2026 Eratas Software LLC. All rights reserved.
