# LogicLoop Foundations

LogicLoop Foundations is organized as a single monorepo with a clean split between:
- `apps/web`: Next.js frontend workspace
- `apps/api`: FastAPI backend workspace
- `docs`: repository, setup, and architecture documentation

## Repository Structure
- `apps/web`
  - frontend package config and Next.js app shell
  - frontend env template at `apps/web/.env.local.example`
- `apps/api`
  - FastAPI application code
  - backend env template at `apps/api/.env.example`
  - local infrastructure compose file at `apps/api/docker-compose.yml`
  - curriculum seeds at `apps/api/app/seeds/curriculum`
- `docs`
  - setup instructions in `docs/setup.md`
  - repository tree in `docs/TREE.md`
  - backend SQL and API docs in `docs/technical`

## Environment Files
- Root shared env template: `.env.example`
- Frontend env template: `apps/web/.env.local.example`
- Backend env template: `apps/api/.env.example`

## Run the Backend
1. Copy `apps/api/.env.example` to `apps/api/.env`
2. Add real Supabase and database values
3. Start local Redis and Postgres:
   - `docker compose -f apps/api/docker-compose.yml up -d`
4. Create a Python virtual environment in `apps/api`
5. Install dependencies from `apps/api/pyproject.toml`
6. Run the Supabase/Postgres schema from `docs/technical/supabase-schema.sql`
7. Seed curriculum:
   - `cd apps/api`
   - `python -m app.scripts.seed_curriculum`
8. Start the API:
   - `uvicorn app.main:app --reload --port 8000`

## Run the Frontend
1. Copy `apps/web/.env.local.example` to `apps/web/.env.local`
2. Add Supabase public values and API URL
3. Install workspace dependencies:
   - `pnpm install`
4. Start frontend:
   - `pnpm --filter web dev`

## Key Backend Paths
- App entrypoint: `apps/api/app/main.py`
- API routes: `apps/api/app/api/v1/routes`
- Models: `apps/api/app/models`
- Services: `apps/api/app/services`
- Validators: `apps/api/app/validators`
- Seeds: `apps/api/app/seeds/curriculum`
- SQL schema: `docs/technical/supabase-schema.sql`

## Key Frontend Paths
- Frontend package config: `apps/web/package.json`
- App router shell: `apps/web/src/app`

## Additional Docs
- [Setup Guide](docs/setup.md)
- [Repository Tree](docs/TREE.md)
- [Sample API Requests](docs/technical/sample-api-requests.md)
