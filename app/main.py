from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException

from app.database import create_tables, pool
from app.routes.documents import router as documents_router
from app.vector_db import COLLECTION_NAME, client, create_collection


@asynccontextmanager
async def lifespan(app: FastAPI):
    pool.open()
    create_tables()
    create_collection()
    yield
    pool.close()


app = FastAPI(
    title="Containerized FastAPI AI API",
    description="Document storage and keyword/semantic search API",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(documents_router)


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/ready")
def ready():
    try:
        with pool.connection() as conn:
            conn.execute("SELECT 1")

        client.get_collection(COLLECTION_NAME)

        return {"status": "ready"}

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Application dependencies are unavailable",
        )


@app.get("/")
def root():
    return {"message": "Document Search API"}
