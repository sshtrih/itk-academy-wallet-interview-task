from fastapi import FastAPI

from app.api.wallets import router as wallets_router
from app.core.config import settings

app = FastAPI(title=settings.app_name)
app.include_router(wallets_router, prefix="/api/v1")
