import logging
from typing import List, Dict, Optional
from langchain_community.llms import Ollama
from langchain.memory import ConversationBufferMemory
from langchain.chains import ConversationalRetrievalChain
from langchain.prompts import PromptTemplate
from config.settings import settings

logger = logging.getLogger(__name__)


class LLMService:
    _llm = None
    _memories: Dict[str, ConversationBufferMemory] = {}

    @classmethod
    def get_llm(cls):
        """Inicializa LLM Ollama"""
        if cls._llm is None:
            logger.info(
                f"Conectando ao Ollama ({settings.OLLAMA_URL}) com modelo {settings.OLLAMA_MODEL}"
            )
            cls._llm = Ollama(
                base_url=settings.OLLAMA_URL,
                model=settings.OLLAMA_MODEL,
                temperature=0.7,
                num_ctx=2048,  # Reduz contexto para economizar memória
                num_gpu=0,  # Força uso de CPU apenas
            )
            logger.info("LLM inicializado")
        return cls._llm

    @classmethod
    def get_memory(cls, session_id: str) -> ConversationBufferMemory:
        """Obtém ou cria memória para uma sessão"""
        if session_id not in cls._memories:
            cls._memories[session_id] = ConversationBufferMemory(
                memory_key="chat_history", return_messages=True, output_key="answer"
            )
        return cls._memories[session_id]

    @classmethod
    async def generate_response(
        cls, question: str, context_docs: List[Dict], session_id: str = "default"
    ) -> str:
        """Gera resposta usando LLM com contexto RAG"""
        try:
            llm = cls.get_llm()
            memory = cls.get_memory(session_id)

            # Prepara contexto dos documentos
            context = "\n\n".join(
                [f"[Fonte: {doc['source']}]\n{doc['content']}" for doc in context_docs]
            )

            # Template do prompt simples para chatbot
            prompt_template = """Você é um assistente inteligente que responde perguntas com base no contexto fornecido.

Contexto:
{context}

Histórico da conversa:
{chat_history}

Pergunta: {question}

Resposta:"""

            prompt = PromptTemplate(
                template=prompt_template,
                input_variables=["context", "chat_history", "question"],
            )

            # Obtém histórico da memória
            chat_history = memory.chat_memory.messages
            history_text = "\n".join(
                [
                    f"{'Usuário' if msg.type == 'human' else 'Assistente'}: {msg.content}"
                    for msg in chat_history[-6:]  # Últimas 3 interações
                ]
            )

            # Gera resposta
            full_prompt = prompt.format(
                context=context[:3000],  # Limita tamanho do contexto
                chat_history=history_text,
                question=question,
            )

            logger.info(f"Gerando resposta para pergunta: {question[:100]}...")
            # Ollama LLM usa invoke síncrono, mas podemos rodar em thread
            import asyncio

            response = await asyncio.to_thread(llm.invoke, full_prompt)

            # Salva na memória
            memory.chat_memory.add_user_message(question)
            memory.chat_memory.add_ai_message(response)

            logger.info("Resposta gerada com sucesso")
            return response.strip()

        except Exception as e:
            logger.error(f"Erro ao gerar resposta: {e}")
            raise
