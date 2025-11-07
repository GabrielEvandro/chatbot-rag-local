import logging
from db.connection import Database
from services.vector_store import VectorStore
from utils.scraper import WebScraper
from config.settings import settings

logger = logging.getLogger(__name__)

class ScrapeService:
    @staticmethod
    async def is_database_empty() -> bool:
        """Verifica se o banco está vazio"""
        try:
            result = await Database.fetch_one("SELECT COUNT(*) as count FROM embeddings")
            count = result['count'] if result else 0
            return count == 0
        except Exception as e:
            logger.error(f"Erro ao verificar banco: {e}")
            return True
    
    @staticmethod
    async def scrape_and_store(url: str = None) -> dict:
        """Executa scraping e armazena embeddings"""
        try:
            target_url = url or settings.SCRAPE_URL
            logger.info(f"Iniciando scraping de {target_url}")
            
            # Faz scraping
            text_content = await WebScraper.scrape_url(target_url)
            
            if not text_content or len(text_content.strip()) == 0:
                raise ValueError("Nenhum conteúdo extraído do scraping")
            
            # Armazena embeddings
            embeddings_count = await VectorStore.store_embeddings(
                content=text_content,
                source="scraping",
                metadata={"url": target_url, "type": "web_scraping"}
            )
            
            return {
                "embeddings_created": embeddings_count,
                "url": target_url
            }
            
        except Exception as e:
            logger.error(f"Erro no scraping: {e}")
            raise

