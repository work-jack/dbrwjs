from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from app.common.exceptions import register_exception_handlers
from app.config import settings
from app.database import engine
from app.scheduler import init_scheduler, shutdown_scheduler
from app.domains.academy.router import router as academy_router
from app.domains.auth.router import router as auth_router
from app.domains.review.router import router as review_router
from app.domains.review.comment_router import router as comment_router
from app.domains.blog_review.router import router as blog_review_router
from app.domains.ai.router import router as ai_router
from app.domains.admin.router import router as admin_router
from app.domains.user.router import router as user_router


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    # Startup: verify DB connection
    async with engine.connect() as conn:
        await conn.execute(
            __import__("sqlalchemy").text("SELECT 1")
        )
    # Start scheduler if enabled
    if settings.SCHEDULER_ENABLED:
        init_scheduler()
    yield
    # Shutdown: stop scheduler and dispose engine
    shutdown_scheduler()
    await engine.dispose()


app = FastAPI(
    title="육전 API",
    description="육아정보전쟁 - 교육기관 검색 및 리뷰 플랫폼",
    version="0.1.0",
    lifespan=lifespan,
)

# Rate limiting
limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Exception handlers
register_exception_handlers(app)

# Routers
app.include_router(academy_router)
app.include_router(admin_router)
app.include_router(ai_router)
app.include_router(auth_router)
app.include_router(blog_review_router)
app.include_router(review_router)
app.include_router(comment_router)
app.include_router(user_router)


@app.get("/health")
async def health_check() -> dict[str, str]:
    return {"status": "ok"}
