from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from qdrant_client.models import PointStruct

from app.database import pool
from app.embeddings import generate_embedding
from app.vector_db import COLLECTION_NAME, client

router = APIRouter(tags=["Documents"])


class DocumentCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    content: str = Field(min_length=1)


class SearchRequest(BaseModel):
    query: str = Field(min_length=1)
    limit: int = Field(default=5, ge=1, le=20)


@router.post("/documents/", status_code=201)
def create_document(document: DocumentCreate):
    with pool.connection() as conn:
        row = conn.execute(
            """
            INSERT INTO documents (title, content)
            VALUES (%s, %s)
            RETURNING id, title, content, created_at;
            """,
            (document.title, document.content),
        ).fetchone()

    vector = generate_embedding(f"{row['title']} {row['content']}")

    client.upsert(
        collection_name=COLLECTION_NAME,
        points=[
            PointStruct(
                id=row["id"],
                vector=vector,
                payload={
                    "document_id": row["id"],
                    "title": row["title"],
                },
            )
        ],
    )

    return dict(row)


@router.get("/documents/")
def get_documents():
    with pool.connection() as conn:
        rows = conn.execute(
            "SELECT id, title, content, created_at FROM documents ORDER BY id"
        ).fetchall()

    return [dict(row) for row in rows]


@router.get("/documents/{document_id}")
def get_document(document_id: int):
    with pool.connection() as conn:
        row = conn.execute(
            "SELECT id, title, content, created_at FROM documents WHERE id = %s",
            (document_id,),
        ).fetchone()

    if row is None:
        raise HTTPException(status_code=404, detail="Document not found")

    return dict(row)


@router.post("/search")
def keyword_search(request: SearchRequest):
    pattern = f"%{request.query}%"

    with pool.connection() as conn:
        rows = conn.execute(
            """
            SELECT id, title, content, created_at
            FROM documents
            WHERE title ILIKE %s OR content ILIKE %s
            ORDER BY id
            LIMIT %s;
            """,
            (pattern, pattern, request.limit),
        ).fetchall()

    return {
        "query": request.query,
        "results": [dict(row) for row in rows],
    }


@router.post("/search/semantic")
def semantic_search(request: SearchRequest):
    query_vector = generate_embedding(request.query)

    search_results = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector,
        limit=request.limit,
        with_payload=True,
    ).points

    if not search_results:
        return {"query": request.query, "results": []}

    document_ids = [point.payload["document_id"] for point in search_results]

    with pool.connection() as conn:
        rows = conn.execute(
            """
            SELECT id, title, content, created_at
            FROM documents
            WHERE id = ANY(%s)
            """,
            (document_ids,),
        ).fetchall()

    documents_by_id = {row["id"]: row for row in rows}

    return {
        "query": request.query,
        "results": [
            {
                "score": point.score,
                "document": dict(
                    documents_by_id[point.payload["document_id"]]
                ),
            }
            for point in search_results
            if point.payload["document_id"] in documents_by_id
        ],
    }
