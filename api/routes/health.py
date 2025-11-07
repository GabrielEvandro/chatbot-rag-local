from litestar import get
from litestar.response import Response
from db.connection import Database
import logging

logger = logging.getLogger(__name__)

@get("/health")
async def health_check() -> dict:
    """Endpoint de verificação de saúde"""
    try:
        # Testa conexão com banco
        await Database.fetch_one("SELECT 1")
        db_status = "connected"
    except Exception as e:
        logger.error(f"Erro na conexão com banco: {e}")
        db_status = "disconnected"
    
    return {
        "status": "healthy" if db_status == "connected" else "degraded",
        "database": db_status
    }

