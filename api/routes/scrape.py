from litestar import post
from litestar.response import Response
from litestar.status_codes import HTTP_200_OK, HTTP_500_INTERNAL_SERVER_ERROR
from services.scrape_service import ScrapeService
import logging

logger = logging.getLogger(__name__)

@post("/scrape")
async def scrape_endpoint() -> dict:
    """Endpoint para executar scraping e gerar embeddings"""
    try:
        logger.info("Endpoint /scrape chamado")
        result = await ScrapeService.scrape_and_store()
        
        return {
            "status": "success",
            "embeddings_created": result["embeddings_created"],
            "message": "Scraping concluído com sucesso"
        }
    except Exception as e:
        logger.error(f"Erro no endpoint /scrape: {e}", exc_info=True)
        return Response(
            content={
                "status": "error",
                "code": "SCRAPE_ERROR",
                "description": str(e),
                "step": "scraping"
            },
            status_code=HTTP_500_INTERNAL_SERVER_ERROR
        )

