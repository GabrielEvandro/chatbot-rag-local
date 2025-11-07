import logging
from db.connection import Database

logger = logging.getLogger(__name__)

async def create_vector_index():
    """Cria índice vetorial após inserção de dados"""
    try:
        # Verifica se já existe
        check_query = """
        SELECT indexname FROM pg_indexes 
        WHERE tablename = 'embeddings' AND indexname = 'embeddings_vector_idx'
        """
        result = await Database.fetch_one(check_query)
        
        if result:
            logger.info("Índice vetorial já existe")
            return
        
        # Verifica se há dados
        count_query = "SELECT COUNT(*) as count FROM embeddings"
        count_result = await Database.fetch_one(count_query)
        
        if count_result and count_result['count'] > 0:
            # Cria índice ivfflat (requer dados na tabela)
            index_query = """
            CREATE INDEX embeddings_vector_idx 
            ON embeddings USING ivfflat (embedding vector_cosine_ops) 
            WITH (lists = 100)
            """
            await Database.execute_query(index_query)
            logger.info("Índice vetorial criado com sucesso")
        else:
            logger.info("Aguardando dados para criar índice vetorial")
    except Exception as e:
        logger.warning(f"Erro ao criar índice vetorial (pode já existir): {e}")

