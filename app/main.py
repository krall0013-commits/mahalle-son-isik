"""FastAPI application entry point."""

from fastapi import FastAPI

from app.api.routes_map import router as echo_router
from app.api.routes_recovery import router as recovery_router
from app.api.routes_runs import router as runs_router

app = FastAPI(title="Mahalle: Son Işık API", version="0.1.0")
app.include_router(runs_router)
app.include_router(recovery_router)
app.include_router(echo_router)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
