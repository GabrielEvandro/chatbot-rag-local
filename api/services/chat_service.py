import logging
import uuid
from typing import Optional, Dict, List
from db.connection import Database
from services.vector_store import VectorStore
from services.llm_service import LLMService
from utils.file_processor import FileProcessor

logger = logging.getLogger(__name__)


class ChatService:
    @staticmethod
    async def process_chat(
        message: str,
        file_content: Optional[bytes] = None,
        filename: Optional[str] = None,
        session_id: Optional[str] = None,
    ) -> Dict:
        """Processa mensagem do chat com suporte a upload de arquivo"""
        try:
            # Gera ou usa session_id
            if not session_id:
                session_id = str(uuid.uuid4())

            # Processa arquivo se fornecido
            if file_content and filename:
                logger.info(f"Processando arquivo: {filename}")
                file_text = FileProcessor.process_file(file_content, filename)

                # Armazena embeddings do arquivo
                await VectorStore.store_embeddings(
                    content=file_text,
                    source=filename,
                    metadata={"type": "uploaded_file"},
                )

            # Busca contexto relevante
            logger.info(f"Buscando contexto para: {message[:100]}...")

            # Se há arquivo, prioriza busca no arquivo enviado
            if file_content and filename:
                # Busca primeiro no arquivo enviado com threshold muito baixo
                similar_docs = await VectorStore.search_similar(
                    query_text=message, limit=10, threshold=0.1, source_filter=filename
                )

                logger.info(
                    f"Encontrados {len(similar_docs)} chunks similares no arquivo {filename}"
                )

                # Se não encontrou chunks similares, pega chunks do arquivo diretamente
                if len(similar_docs) == 0:
                    logger.info(
                        f"Nenhum chunk similar encontrado, buscando chunks do arquivo diretamente"
                    )
                    file_docs = await VectorStore.get_documents_by_source(
                        filename, limit=10
                    )
                    similar_docs = file_docs
                    logger.info(
                        f"Usando {len(similar_docs)} chunks do arquivo {filename}"
                    )

                # Se ainda não encontrou suficiente, busca em outros (mas com menor prioridade)
                if len(similar_docs) < 3:
                    other_docs = await VectorStore.search_similar(
                        query_text=message,
                        limit=2,  # Poucos documentos de outras fontes
                        threshold=0.6,
                        exclude_source=filename,
                    )
                    # Adiciona outros documentos no final (menor prioridade)
                    similar_docs.extend(other_docs)
                    logger.info(
                        f"Adicionados {len(other_docs)} chunks de outras fontes"
                    )
            else:
                # Busca normal sem arquivo
                similar_docs = await VectorStore.search_similar(
                    query_text=message, limit=5, threshold=0.6
                )

            if not similar_docs:
                logger.warning("Nenhum documento similar encontrado")
                similar_docs = []

            # Gera resposta com LLM
            response = await LLMService.generate_response(
                question=message, context_docs=similar_docs, session_id=session_id
            )

            # Extrai fontes
            sources = list(set([doc["source"] for doc in similar_docs]))
            if file_content and filename:
                sources.append(filename)

            # Salva no histórico
            await ChatService.save_history(
                session_id=session_id,
                user_message=message,
                bot_response=response,
                sources=sources,
            )

            # Obtém histórico completo
            history = await ChatService.get_history(session_id)

            return {
                "response": response,
                "session_id": session_id,
                "sources": sources,
                "history": history,
            }

        except Exception as e:
            logger.error(f"Erro ao processar chat: {e}", exc_info=True)
            raise

    @staticmethod
    async def save_history(
        session_id: str, user_message: str, bot_response: str, sources: List[str]
    ):
        """Salva interação no histórico"""
        try:
            query = """
            INSERT INTO chat_history (session_id, user_message, bot_response, sources)
            VALUES ($1, $2, $3, $4)
            """
            await Database.execute_query(
                query, session_id, user_message, bot_response, sources
            )
            logger.info(f"Histórico salvo para sessão {session_id}")
        except Exception as e:
            logger.error(f"Erro ao salvar histórico: {e}")

    @staticmethod
    async def get_history(session_id: str, limit: int = 10) -> List[Dict]:
        """Obtém histórico de uma sessão"""
        try:
            query = """
            SELECT user_message, bot_response, sources, created_at
            FROM chat_history
            WHERE session_id = $1
            ORDER BY created_at DESC
            LIMIT $2
            """
            results = await Database.fetch_query(query, session_id, limit)

            history = []
            for row in results:
                history.append(
                    {
                        "user": row["user_message"],
                        "bot": row["bot_response"],
                        "sources": row["sources"],
                        "timestamp": (
                            row["created_at"].isoformat() if row["created_at"] else None
                        ),
                    }
                )

            return list(reversed(history))  # Ordem cronológica
        except Exception as e:
            logger.error(f"Erro ao obter histórico: {e}")
            return []
