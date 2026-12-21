import asyncio
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.config import get_settings
from app.database import Base, SessionLocal, engine
from app.routers import auth, graph, ingestion, learners, pipeline
from app.services.pipeline import background_pipeline_loop, seed_default_pipeline_sources
from app.services.seed_data import seed_initial_graph

settings = get_settings()


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_initial_graph(db)
        seed_default_pipeline_sources(db)
    finally:
        db.close()

    bg_task = None
    if settings.pipeline_auto_enabled:
        bg_task = asyncio.create_task(background_pipeline_loop(settings.pipeline_interval_minutes))
    try:
        yield
    finally:
        if bg_task is not None:
            bg_task.cancel()


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(graph.router)
app.include_router(learners.router)
app.include_router(ingestion.router)
app.include_router(pipeline.router)


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "app": settings.app_name,
        "database": "postgresql" if "postgresql" in settings.effective_database_url else "sqlite-dev",
    }


# Serve built React SPA when running inside the unified production container (/app/static)
STATIC_DIR = Path(__file__).resolve().parent.parent / "static"
if STATIC_DIR.is_dir():
    assets_dir = STATIC_DIR / "assets"
    if assets_dir.is_dir():
        app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")

    @app.get("/{full_path:path}")
    def serve_spa(full_path: str):
        candidate = STATIC_DIR / full_path
        if full_path and candidate.is_file():
            return FileResponse(candidate)
        return FileResponse(STATIC_DIR / "index.html")
