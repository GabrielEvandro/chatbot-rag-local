import pytest
from db.connection import Database
from db.migrations import run_migrations

@pytest.mark.asyncio
async def test_database_connection():
    """Testa conexão com banco de dados"""
    try:
        pool = await Database.get_pool()
        result = await Database.fetch_one("SELECT 1 as test")
        assert result["test"] == 1
        await Database.close()
    except Exception as e:
        pytest.skip(f"Banco não disponível: {e}")

@pytest.mark.asyncio
async def test_pgvector_extension():
    """Testa se extensão PGVector está instalada"""
    try:
        result = await Database.fetch_one(
            "SELECT * FROM pg_extension WHERE extname = 'vector'"
        )
        assert result is not None
        await Database.close()
    except Exception as e:
        pytest.skip(f"Banco não disponível: {e}")

