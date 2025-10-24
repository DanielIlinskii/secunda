from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from core.API.v1 import routes

app = FastAPI(
    title="Справочник организаций API",
    description="API для управления организациями, зданиями и деятельностью",
    version="1.0.0",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(routes.router)


@app.get("/")
async def root() -> dict:
    return {"message": "API воркает", "docs": "/docs"}


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}
