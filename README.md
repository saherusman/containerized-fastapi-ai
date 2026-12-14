# Containerized FastAPI AI API

A document storage and search API using FastAPI, PostgreSQL, Qdrant and FastEmbed.

## Architecture
Client -> Nginx -> FastAPI -> PostgreSQL and Qdrant

## Features
- FastAPI REST API and OpenAPI documentation
- PostgreSQL document storage
- Qdrant vector storage and semantic search
- FastEmbed embeddings
- Nginx reverse proxy
- Docker Compose private networks and named volumes
- Docker secrets for database passwords
- Multi-stage non-root Docker image
- Pytest, GitHub Actions and Trivy scanning
- GHCR versioned image publishing

## Setup
1. Copy .env.example to .env.
2. Create secrets/db_password with your database password.
3. Run docker compose up -d --build.

## Run tests
docker compose run --build --rm test

## API examples
- Health: curl http://127.0.0.1/health
- Readiness: curl http://127.0.0.1/ready
- List documents: curl http://127.0.0.1/documents/
- OpenAPI docs: http://127.0.0.1/docs

## Design decisions
- PostgreSQL stores original documents.
- Qdrant stores embeddings for semantic search.
- Nginx is the only host-published service.
- Backend network is internal.
- Named volumes preserve data.
- Docker secrets protect database credentials.
- Runtime uses a non-root user.
