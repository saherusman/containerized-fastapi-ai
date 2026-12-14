from pathlib import Path

from psycopg import conninfo
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from app.config import settings


def get_db_password() -> str:
    password_file = Path(settings.DB_PASSWORD_FILE)
    return password_file.read_text().strip()


connection_string = conninfo.make_conninfo(
    host=settings.DB_HOST,
    port=settings.DB_PORT,
    dbname=settings.DB_NAME,
    user=settings.DB_USER,
    password=get_db_password(),
)

pool = ConnectionPool(
    conninfo=connection_string,
    min_size=2,
    max_size=10,
    open=False,
    kwargs={"row_factory": dict_row},
)


def create_tables() -> None:
    with pool.connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS documents (
                id BIGSERIAL PRIMARY KEY,
                title VARCHAR(255) NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
            );
            """
        )
