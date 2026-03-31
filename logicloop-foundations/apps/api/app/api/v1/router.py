from fastapi import APIRouter

from app.api.v1.routes import ai, auth, courses, exercises, health, lessons, modules, onboarding, progress, projects, public, quizzes, tracks


api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(public.router, prefix="/public", tags=["public"])
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(onboarding.router, tags=["onboarding"])
api_router.include_router(tracks.router, tags=["tracks"])
api_router.include_router(courses.router, tags=["courses"])
api_router.include_router(modules.router, tags=["modules"])
api_router.include_router(lessons.router, tags=["lessons"])
api_router.include_router(exercises.router, tags=["exercises"])
api_router.include_router(quizzes.router, tags=["quizzes"])
api_router.include_router(projects.router, tags=["projects"])
api_router.include_router(progress.router, tags=["progress"])
api_router.include_router(ai.router, tags=["ai"])
