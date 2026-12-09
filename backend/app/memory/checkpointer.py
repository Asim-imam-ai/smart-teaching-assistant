# """AsyncPostgresSaver for deployment; in-memory checkpointer reserved for tests."""
# from contextlib import asynccontextmanager
# import base64
# from sqlalchemy.engine import make_url
# from app.core.config import get_settings

# def checkpoint_dsn() -> str:
#     settings = get_settings()
#     override = getattr(settings, "langgraph_checkpoint_url", "")
#     if override: return override
#     url = make_url(settings.database_url)
#     if url.drivername.startswith("sqlite"):
#         raise RuntimeError("Durable checkpointer requires PostgreSQL")
#     query = dict(url.query)
#     if "ssl" in query:
#         query["sslmode"] = query.pop("ssl")
#     return url.set(drivername="postgresql", query=query).render_as_string(hide_password=False)

# @asynccontextmanager
# async def create_checkpointer():
#     from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
#     from langgraph.checkpoint.serde.encrypted import EncryptedSerializer
#     settings = get_settings()
#     # Secure environments should set LANGGRAPH_AES_KEY (base64); require it for persistence.
#     key = getattr(settings, "langgraph_aes_key", "")
#     if not key: raise RuntimeError("LANGGRAPH_AES_KEY must be configured for durable checkpoints")
#     try:
#         key_bytes = base64.b64decode(key, validate=True)
#     except (ValueError, base64.binascii.Error) as exc:
#         raise RuntimeError("LANGGRAPH_AES_KEY must be a base64 encoded AES key") from exc
#     if len(key_bytes) not in (16, 24, 32):
#         raise RuntimeError("LANGGRAPH_AES_KEY must decode to a 16/24/32-byte AES key")
#     serde = EncryptedSerializer.from_pycryptodome_aes(key=key_bytes)
#     async with AsyncPostgresSaver.from_conn_string(checkpoint_dsn(), serde=serde) as saver:
#         await saver.setup()
#         yield saver







"""PostgreSQL-backed LangGraph checkpointer with encrypted serialization."""

import base64
import binascii

from contextlib import asynccontextmanager

from sqlalchemy.engine import make_url


def checkpoint_dsn() -> str:
    """Convert the application database URL into a psycopg-compatible URL."""

    from app.core.config import get_settings

    settings = get_settings()

    override = (
        getattr(settings, "langgraph_checkpoint_url", "") or ""
    ).strip()

    raw_url = override or settings.database_url

    url = make_url(raw_url)

    if url.drivername.startswith("sqlite"):
        raise RuntimeError(
            "Durable LangGraph checkpoints require PostgreSQL."
        )

    if not url.drivername.startswith("postgresql") and url.drivername != "postgres":
        raise RuntimeError(
            "LangGraph checkpoint database must use PostgreSQL."
        )

    query = dict(url.query)

    # Convert SQLAlchemy/asyncpg SSL configuration into psycopg format.
    ssl_value = query.pop("ssl", None)

    if ssl_value is not None and "sslmode" not in query:
        if isinstance(ssl_value, bool):
            query["sslmode"] = (
                "require" if ssl_value else "disable"
            )
        elif isinstance(ssl_value, str):
            normalized = ssl_value.lower()

            if normalized in {"true", "1", "yes"}:
                query["sslmode"] = "require"
            elif normalized in {"false", "0", "no"}:
                query["sslmode"] = "disable"
            else:
                query["sslmode"] = ssl_value
        else:
            query["sslmode"] = ssl_value

    # LangGraph's psycopg saver expects a PostgreSQL psycopg connection.
    return url.set(
        drivername="postgresql",
        query=query,
    ).render_as_string(hide_password=False)


def build_encrypted_serializer():
    """Create an encrypted serializer using the configured AES key."""

    from langgraph.checkpoint.serde.encrypted import EncryptedSerializer
    from app.core.config import get_settings

    settings = get_settings()

    encoded_key = (
        getattr(settings, "langgraph_aes_key", "") or ""
    ).strip()

    if not encoded_key:
        raise RuntimeError(
            "LANGGRAPH_AES_KEY must be configured "
            "when durable checkpoints are enabled."
        )

    try:
        key_bytes = base64.b64decode(
            encoded_key,
            validate=True,
        )
    except (ValueError, binascii.Error) as exc:
        raise RuntimeError(
            "LANGGRAPH_AES_KEY must be a valid base64-encoded AES key."
        ) from exc

    if len(key_bytes) not in (16, 24, 32):
        raise RuntimeError(
            "LANGGRAPH_AES_KEY must decode to "
            "16, 24, or 32 bytes."
        )

    return EncryptedSerializer.from_pycryptodome_aes(
        key=key_bytes,
    )


@asynccontextmanager
async def create_checkpointer():
    """Create and manage a pooled PostgreSQL LangGraph checkpointer."""

    from psycopg_pool import AsyncConnectionPool
    from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver

    serializer = build_encrypted_serializer()

    pool = AsyncConnectionPool(
        conninfo=checkpoint_dsn(),
        min_size=1,
        max_size=10,
        timeout=15.0,
        max_lifetime=300.0,
        max_idle=120.0,
        reconnect_timeout=30.0,
        check=AsyncConnectionPool.check_connection,
        kwargs={
            "autocommit": True,
            "prepare_threshold": 0,
            "connect_timeout": 10,
            "keepalives": 1,
            "keepalives_idle": 30,
            "keepalives_interval": 10,
            "keepalives_count": 3,
        },
        open=False,
    )

    try:
        await pool.open(wait=True)

        checkpointer = AsyncPostgresSaver(
            pool,
            serde=serializer,
        )

        # Create the required checkpoint tables and indexes.
        await checkpointer.setup()

        yield checkpointer

    finally:
        await pool.close()
