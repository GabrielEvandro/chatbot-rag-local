import asyncio
import logging
from contextlib import asynccontextmanager
from litestar import Litestar, Router
from config.logging_config import logger
from config.settings import settings
from db.connection import Database
from db.migrations import run_migrations
from services.scrape_service import ScrapeService
from routes import health, scrape, chat


@asynccontextmanager
async def lifespan(app: Litestar):
    """Gerencia ciclo de vida da aplicação"""
    logger.info("Iniciando aplicação...")

    try:
        # Aguarda banco estar pronto
        await asyncio.sleep(2)

        # Executa migrações
        await run_migrations()
        logger.info("Migrações concluídas")

        # Verifica se banco está vazio e executa scraping inicial
        if await ScrapeService.is_database_empty():
            logger.info("Banco vazio detectado. Executando scraping inicial...")
            try:
                await ScrapeService.scrape_and_store()
                logger.info("Scraping inicial concluído")
            except Exception as e:
                logger.warning(f"Erro no scraping inicial (continuando): {e}")

        logger.info("Aplicação iniciada com sucesso")
        yield

    except Exception as e:
        logger.error(f"Erro na inicialização: {e}", exc_info=True)
        raise
    finally:
        await Database.close()
        logger.info("Aplicação finalizada")


# Rotas
router = Router(
    path="/",
    route_handlers=[
        health.health_check,
        scrape.scrape_endpoint,
        chat.chat_endpoint,
    ],
)

# Configuração CORS
from litestar.config.cors import CORSConfig

cors_config = CORSConfig(
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Aplicação Litestar
app = Litestar(
    route_handlers=[router],
    cors_config=cors_config,
    lifespan=[lifespan],
    debug=settings.LOG_LEVEL == "DEBUG",
)

if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
