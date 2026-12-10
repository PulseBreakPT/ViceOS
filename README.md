# ViceOS

**Your unofficial Grand Theft Auto VI companion.** Explore Leonida, discover the game's catalogues, plan your progress and find guides in one place.

[![CI](https://github.com/PulseBreakPT/ViceOS/actions/workflows/ci.yml/badge.svg)](https://github.com/PulseBreakPT/ViceOS/actions/workflows/ci.yml)
[![Pages](https://github.com/PulseBreakPT/ViceOS/actions/workflows/pages.yml/badge.svg)](https://github.com/PulseBreakPT/ViceOS/actions/workflows/pages.yml)

**Website:** [https://pulsebreakpt.github.io/ViceOS/](https://pulsebreakpt.github.io/ViceOS/) (GitHub Pages; availability depends on successful deployment).

[Repository](https://github.com/PulseBreakPT/ViceOS) · [Actions](https://github.com/PulseBreakPT/ViceOS/actions) · [Report an issue](https://github.com/PulseBreakPT/ViceOS/issues)

## Explore ViceOS

- **Discover:** interactive maps, locations, businesses, characters, wildlife and secrets.
- **Garage:** vehicle and weapon catalogues, comparisons, tier lists and build tools.
- **Progress:** missions, achievements, trophies, collectibles, checklists and planning.
- **Guides and story:** walkthroughs, gameplay systems, editions and spoiler-aware content.
- **Play:** quizzes, trivia, daily games and community-oriented pages.
- **Creator kit:** media, data and creator resources.

Availability and completeness vary by feature. Source labels distinguish official, community, speculative and unknown information.

## Architecture

| Layer | Technology |
| --- | --- |
| Frontend | React 19, React Router, CRACO, Tailwind CSS, Radix/shadcn components, SWR |
| Backend | Python, FastAPI, Uvicorn, Motor |
| Database | MongoDB |
| Data | JSON source snapshots, individual record sheets, generated route reports |
| Delivery | GitHub Actions; GitHub Pages read-only snapshot mode; optional external API hosting |

```text
frontend/                 React application
backend/server.py         FastAPI entry point
backend/catalog.py        Catalogue assembly
backend/records.py        Record loader
backend/sitemap.py        Route registry
backend/content/          Editorial pages and record sheets
backend/data/             Source snapshots
backend/generated/        Generated route and coverage reports
.github/workflows/        CI and Pages deployment
```

## Local development

Prerequisites: Node.js 22, Yarn Classic 1.22.22, Python 3.12 and MongoDB. Start MongoDB before launching the API.

```bash
git clone https://github.com/PulseBreakPT/ViceOS.git
cd ViceOS
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export MONGO_URL=mongodb://127.0.0.1:27017
export DB_NAME=viceos
export CORS_ORIGINS=http://localhost:3000
uvicorn server:app --host 127.0.0.1 --port 8001 --reload
```

In another terminal, from the repository root:

```bash
cd frontend
yarn install
REACT_APP_BACKEND_URL=http://127.0.0.1:8001 yarn start
```

Open http://localhost:3000. API documentation: http://127.0.0.1:8001/docs.

Some dependencies originate from Emergent and may require access to its package infrastructure. No Yarn lockfile was committed when CI was introduced; commit a validated yarn.lock to enable frozen installs.

## Deployment

GitHub Pages serves a read-only snapshot of the same committed data, generated at build time. Catalogues, search, maps, record sheets and local games work without a hosted database. Direct message submissions and live synchronization require the full FastAPI/MongoDB service.

For optional live mode:

1. Host the backend on a Python-capable service with a persistent MongoDB instance. Set `MONGO_URL`, `DB_NAME` and `CORS_ORIGINS=https://pulsebreakpt.github.io` in the backend environment.
2. In [Actions variables](https://github.com/PulseBreakPT/ViceOS/settings/variables/actions), create `VICEOS_API_URL` with the public HTTPS backend base URL, without the `/api` suffix. This value is public, not a credential.
3. In [Pages settings](https://github.com/PulseBreakPT/ViceOS/settings/pages), select **GitHub Actions** as the source.
4. Run the [Pages deployment workflow](https://github.com/PulseBreakPT/ViceOS/actions/workflows/pages.yml) or push to main.

Pages builds use the `/ViceOS/` asset prefix and hash-based routing for direct links and refreshes. Local and full-stack hosting retain browser routing. Deployment checks API reachability and cross-origin access before publishing. Without the API variable, the workflow automatically publishes the read-only snapshot edition. Data is refreshed on each successful deployment; the static quiz implementation may differ from the live API.

## Quality gates

CI runs on pushes to main and pull requests. It validates Python syntax, committed JSON, record identities, catalogue generation, frontend tests (if present) and a production build. It does not claim full end-to-end coverage. The Pages workflow builds only for main, after CI succeeds or on manual dispatch, validates the public API and publishes using the GitHub Pages environment.

## Sources and editorial policy

ViceOS uses official [Rockstar Games](https://www.rockstargames.com/VI) material and community sources including [GTA Town](https://gtatown.com/) and [Open GTA 6 Map](https://github.com/fbritoferreira/gta6). Preserve attribution, verify claims against their sources, and follow applicable data and media licences. Open GTA 6 Map data is identified in the project as CC BY 4.0. Report corrections through GitHub issues.

## Disclaimer

ViceOS is an independent, unofficial fan project, not affiliated with or endorsed by Rockstar Games or Take-Two Interactive. Grand Theft Auto and related trademarks belong to their respective owners. Third-party assets and data retain their respective rights and licence terms.

## Official media pipeline

Original packs are retained under `media/gtavi/`. CI and Pages generate responsive WebP derivatives and the local lookup index before building. To prepare them for local development, from the repository root use `python -m pip install Pillow==11.3.0` and `python scripts/prepare_official_media.py` before `yarn start` or `yarn build`. Do not commit generated derivatives or the generated index. Media outside the verified archive keeps its original source. Edition images depict the published configuration, not unrelated base models. All artwork remains © Rockstar Games.
