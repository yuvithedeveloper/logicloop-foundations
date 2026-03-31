# Setup Guide

## Overview
This repository is a monorepo with:
- `apps/web` for the Next.js frontend
- `apps/api` for the FastAPI backend

## Shared Setup
1. Review `.env.example`
2. Prepare app-specific env files:
   - `apps/web/.env.local`
   - `apps/api/.env`

## Backend Setup
1. Copy `apps/api/.env.example` to `apps/api/.env`
2. Fill these values:
   - `DATABASE_URL`
   - `REDIS_URL`
   - `SUPABASE_URL`
   - `SUPABASE_ANON_KEY`
   - `SUPABASE_SERVICE_ROLE_KEY`
   - `SUPABASE_JWT_SECRET`
   - `OPENAI_API_KEY`
3. Start local infrastructure:
   - `docker compose -f apps/api/docker-compose.yml up -d`
4. Create a Python virtual environment inside `apps/api`
5. Install backend dependencies from `apps/api/pyproject.toml`
6. Run the SQL in `docs/technical/supabase-schema.sql`
7. Seed curriculum:
   - `cd apps/api`
   - `python -m app.scripts.seed_curriculum`
8. Start the API:
   - `uvicorn app.main:app --reload --port 8000`
9. Verify:
   - `GET http://localhost:8000/api/v1/health`

## Frontend Setup
1. Copy `apps/web/.env.local.example` to `apps/web/.env.local`
2. Fill these values:
   - `NEXT_PUBLIC_API_URL`
   - `NEXT_PUBLIC_SUPABASE_URL`
   - `NEXT_PUBLIC_SUPABASE_ANON_KEY`
3. Install workspace dependencies:
   - `pnpm install`
4. Start the frontend:
   - `pnpm --filter web dev`

## Useful Commands
- Backend:
  - `cd apps/api`
  - `uvicorn app.main:app --reload --port 8000`
  - `pytest`
- Frontend:
  - `pnpm --filter web dev`
- Workspace:
  - `pnpm build`
  - `pnpm lint`

## Notes
- Local backend infrastructure compose file lives at `apps/api/docker-compose.yml`
- Curriculum seed data lives at `apps/api/app/seeds/curriculum`
