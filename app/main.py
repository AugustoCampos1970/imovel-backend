"""Aplicação FastAPI do ImóvelFácil."""

import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import UPLOAD_DIR
from app.database import SessionLocal
from app.routers import auth, favorites, properties, uploads
from app.seed import seed_if_empty

API_VERSION = "1.2.0"


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Migra, cria as tabelas e popula dados de exemplo na primeira execução.
    with SessionLocal() as db:
        seed_if_empty(db)
    yield


app = FastAPI(
    title="ImóvelFácil API",
    description="API do portal imobiliário ImóvelFácil",
    version=API_VERSION,
    lifespan=lifespan,
)

extra_origins = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", "").split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "https://augustocampos1970.github.io",
        *extra_origins,
    ],
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Path(UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

app.include_router(properties.router)
app.include_router(favorites.router)
app.include_router(auth.router)
app.include_router(uploads.router)


@app.get("/")
def root():
    return {"message": "ImóvelFácil API funcionando! Acesse /docs para a documentação."}


@app.get("/api/health")
def health_check():
    return {"status": "ok", "version": API_VERSION}
