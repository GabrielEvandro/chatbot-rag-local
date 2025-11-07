import logging
from typing import List
from langchain.text_splitter import RecursiveCharacterTextSplitter

logger = logging.getLogger(__name__)

class TextChunker:
    @staticmethod
    def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
        """Divide texto em chunks com overlap usando LangChain RecursiveCharacterTextSplitter"""
        if not text or len(text.strip()) == 0:
            return []
        
        # Cria splitter do LangChain com separadores hierárquicos
        # Tenta quebrar primeiro por parágrafos, depois por linhas, depois por sentenças, etc.
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=overlap,
            length_function=len,
            separators=["\n\n", "\n", ". ", "! ", "? ", " ", ""]  # Ordem de prioridade para quebra
        )
        
        # Divide o texto usando o splitter do LangChain
        chunks = splitter.split_text(text)
        
        logger.info(f"Texto dividido em {len(chunks)} chunks usando LangChain")
        return chunks

