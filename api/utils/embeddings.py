import logging
from sentence_transformers import SentenceTransformer
import numpy as np

logger = logging.getLogger(__name__)

class EmbeddingGenerator:
    _model: SentenceTransformer = None
    
    @classmethod
    def get_model(cls) -> SentenceTransformer:
        if cls._model is None:
            logger.info("Carregando modelo de embeddings...")
            # Modelo multilíngue e eficiente
            cls._model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
            logger.info("Modelo de embeddings carregado")
        return cls._model
    
    @classmethod
    def generate_embedding(cls, text: str) -> list:
        """Gera embedding para um texto"""
        try:
            model = cls.get_model()
            embedding = model.encode(text, convert_to_numpy=True)
            return embedding.tolist()
        except Exception as e:
            logger.error(f"Erro ao gerar embedding: {e}")
            raise
    
    @classmethod
    def generate_embeddings_batch(cls, texts: list[str]) -> list[list]:
        """Gera embeddings para múltiplos textos"""
        try:
            model = cls.get_model()
            embeddings = model.encode(texts, convert_to_numpy=True, batch_size=32)
            return embeddings.tolist()
        except Exception as e:
            logger.error(f"Erro ao gerar embeddings em lote: {e}")
            raise

