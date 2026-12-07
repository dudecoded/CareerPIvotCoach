import os
from sqlalchemy import inspect, text
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes.assessments import router as assessments_router
from app.api.routes.careers import router as careers_router
from app.api.routes.coach import router as coach_router
from app.api.routes.tools import router as tools_router
from app.api.routes.interview import router as interview_router
from app.api.routes.auth import router as auth_router
from app.api.routes.profile import router as profile_router
from app.api.routes.analytics import router as analytics_router
from app.api.routes.learning import router as learning_router
from app.db.database import Base, engine
from app.models.assessment import Assessment  # noqa: F401
from app.models.user import User  # noqa: F401
from app.models.post import Post, PostLike, PostBookmark, PostComment  # noqa: F401
from app.api.routes.posts import router as posts_router

Base.metadata.create_all(bind=engine)

# Keep the legacy SQLite migration local-only; production PostgreSQL is created
# from the current SQLAlchemy metadata above.
if engine.dialect.name == "sqlite":
    with engine.begin() as connection:
        columns = [column["name"] for column in inspect(engine).get_columns("assessments")]
        if "user_id" not in columns:
            connection.execute(
                text("ALTER TABLE assessments ADD COLUMN user_id INTEGER REFERENCES users(id)")
            )

app = FastAPI(
    title="CareerPivotCoach API",
    description="Personalised career transition planning and assessment API",
    version="1.3.0",
)

default_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:5174",
    "http://127.0.0.1:5174",
    "https://career-pivot-coach-uzz2.vercel.app",
    "https://career-pivot-coach-git-main-uzz2.vercel.app",
]
configured_origins = os.getenv("FRONTEND_ORIGINS", "")
allowed_origins = [
    origin.strip()
    for origin in configured_origins.split(",")
    if origin.strip()
] or default_origins

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)

for router in (
    auth_router,
    profile_router,
    analytics_router,
    learning_router,
    assessments_router,
    careers_router,
    coach_router,
    tools_router,
    interview_router,
    posts_router,
):
    app.include_router(router)


@app.get("/")
def root():
    return {"message": "Welcome to CareerPivotCoach API", "status": "running"}


@app.get("/api/health")
def health():
    return {"status": "healthy"}
