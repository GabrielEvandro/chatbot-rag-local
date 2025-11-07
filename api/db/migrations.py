import asyncpg
import logging
from db.connection import Database

logger = logging.getLogger(__name__)

async def create_extensions():
    """Cria extensão PGVector se não existir"""
    try:
        await Database.execute_query("CREATE EXTENSION IF NOT EXISTS vector;")
        logger.info("Extensão PGVector verificada/criada")
    except Exception as e:
        logger.error(f"Erro ao criar extensão PGVector: {e}")
        raise

async def create_embeddings_table():
    """Cria tabela de embeddings se não existir"""
    try:
        query = """
        CREATE TABLE IF NOT EXISTS embeddings (
            id SERIAL PRIMARY KEY,
            content TEXT NOT NULL,
            embedding vector(384),
            metadata JSONB DEFAULT '{}'::jsonb,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            source VARCHAR(255),
            chunk_index INTEGER
        );
        
        -- Índice será criado após inserção de dados
        -- CREATE INDEX IF NOT EXISTS embeddings_vector_idx 
        -- ON embeddings USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100);
        
        CREATE INDEX IF NOT EXISTS embeddings_source_idx 
        ON embeddings(source);
        """
        await Database.execute_query(query)
        logger.info("Tabela embeddings verificada/criada")
    except Exception as e:
        logger.error(f"Erro ao criar tabela embeddings: {e}")
        raise

async def create_chat_history_table():
    """Cria tabela de histórico de chat"""
    try:
        query = """
        CREATE TABLE IF NOT EXISTS chat_history (
            id SERIAL PRIMARY KEY,
            session_id VARCHAR(255) NOT NULL,
            user_message TEXT NOT NULL,
            bot_response TEXT NOT NULL,
            sources TEXT[],
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        
        CREATE INDEX IF NOT EXISTS chat_history_session_idx 
        ON chat_history(session_id);
        """
        await Database.execute_query(query)
        logger.info("Tabela chat_history verificada/criada")
    except Exception as e:
        logger.error(f"Erro ao criar tabela chat_history: {e}")
        raise

async def run_migrations():
    """Executa todas as migrações"""
    logger.info("Iniciando migrações do banco de dados...")
    try:
        await create_extensions()
        await create_embeddings_table()
        await create_chat_history_table()
        logger.info("Migrações concluídas com sucesso")
    except Exception as e:
        logger.error(f"Erro nas migrações: {e}")
        raise

