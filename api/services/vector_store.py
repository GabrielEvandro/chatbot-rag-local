import logging
import json
from typing import List, Dict, Optional
from db.connection import Database
from db.indexes import create_vector_index
from utils.embeddings import EmbeddingGenerator
from utils.text_chunker import TextChunker

logger = logging.getLogger(__name__)


class VectorStore:
    @staticmethod
    async def store_embeddings(
        content: str,
        source: str = "scraping",
        metadata: Optional[Dict] = None,
        chunk_size: int = 500,
    ) -> int:
        """Armazena embeddings no banco"""
        try:
            # Divide em chunks
            chunks = TextChunker.chunk_text(content, chunk_size=chunk_size)

            if not chunks:
                logger.warning("Nenhum chunk gerado do conteúdo")
                return 0

            # Gera embeddings em lote
            logger.info(f"Gerando {len(chunks)} embeddings...")
            embeddings = EmbeddingGenerator.generate_embeddings_batch(chunks)

            # Insere no banco
            count = 0
            for idx, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
                metadata_dict = metadata.copy() if metadata else {}
                metadata_dict["chunk_index"] = idx

                query = """
                INSERT INTO embeddings (content, embedding, metadata, source, chunk_index)
                VALUES ($1, $2::vector, $3::jsonb, $4, $5)
                """

                await Database.execute_query(
                    query, chunk, str(embedding), json.dumps(metadata_dict), source, idx
                )
                count += 1

            logger.info(f"{count} embeddings armazenados no banco")

            # Tenta criar índice vetorial se ainda não existe
            if count > 0:
                await create_vector_index()

            return count

        except Exception as e:
            logger.error(f"Erro ao armazenar embeddings: {e}")
            raise

    @staticmethod
    async def search_similar(
        query_text: str,
        limit: int = 5,
        threshold: float = 0.7,
        source_filter: Optional[str] = None,
        exclude_source: Optional[str] = None,
    ) -> List[Dict]:
        """Busca textos similares usando busca vetorial"""
        try:
            # Gera embedding da query
            query_embedding = EmbeddingGenerator.generate_embedding(query_text)

            # Monta query com filtros opcionais
            where_clause = "WHERE 1 - (embedding <=> $1::vector) > $2"
            params = [str(query_embedding), threshold]
            param_idx = 3

            if source_filter:
                where_clause += f" AND source = ${param_idx}"
                params.append(source_filter)
                param_idx += 1

            if exclude_source:
                where_clause += f" AND source != ${param_idx}"
                params.append(exclude_source)
                param_idx += 1

            search_query = f"""
            SELECT 
                id,
                content,
                source,
                metadata,
                1 - (embedding <=> $1::vector) as similarity
            FROM embeddings
            {where_clause}
            ORDER BY embedding <=> $1::vector
            LIMIT ${param_idx}
            """

            params.append(limit)

            results = await Database.fetch_query(search_query, *params)

            similar_docs = []
            for row in results:
                similar_docs.append(
                    {
                        "id": row["id"],
                        "content": row["content"],
                        "source": row["source"],
                        "metadata": row["metadata"],
                        "similarity": float(row["similarity"]),
                    }
                )

            logger.info(f"Encontrados {len(similar_docs)} documentos similares")
            return similar_docs

        except Exception as e:
            logger.error(f"Erro na busca vetorial: {e}")
            raise

    @staticmethod
    async def get_documents_by_source(source: str, limit: int = 10) -> List[Dict]:
        """Obtém documentos de uma fonte específica sem busca por similaridade"""
        try:
            query = """
            SELECT 
                id,
                content,
                source,
                metadata
            FROM embeddings
            WHERE source = $1
            ORDER BY chunk_index ASC
            LIMIT $2
            """

            results = await Database.fetch_query(query, source, limit)

            docs = []
            for row in results:
                docs.append(
                    {
                        "id": row["id"],
                        "content": row["content"],
                        "source": row["source"],
                        "metadata": row["metadata"],
                        "similarity": 1.0,  # Similaridade máxima já que é do arquivo
                    }
                )

            logger.info(f"Obtidos {len(docs)} documentos da fonte {source}")
            return docs

        except Exception as e:
            logger.error(f"Erro ao obter documentos por fonte: {e}")
            raise
