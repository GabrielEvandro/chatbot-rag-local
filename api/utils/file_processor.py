import logging
import io
from typing import Optional
import PyPDF2
import pdfplumber
import pandas as pd
import pytesseract
from PIL import Image

logger = logging.getLogger(__name__)

class FileProcessor:
    @staticmethod
    def process_pdf(file_content: bytes, filename: str) -> str:
        """Extrai texto de PDF"""
        try:
            text_content = []
            
            # Tenta com pdfplumber primeiro (melhor para tabelas)
            try:
                pdf_file = io.BytesIO(file_content)
                with pdfplumber.open(pdf_file) as pdf:
                    for page in pdf.pages:
                        text = page.extract_text()
                        if text:
                            text_content.append(text)
            except Exception as e:
                logger.warning(f"Erro com pdfplumber, tentando PyPDF2: {e}")
                # Fallback para PyPDF2
                pdf_file = io.BytesIO(file_content)
                pdf_reader = PyPDF2.PdfReader(pdf_file)
                for page in pdf_reader.pages:
                    text = page.extract_text()
                    if text:
                        text_content.append(text)
            
            result = "\n\n".join(text_content)
            logger.info(f"PDF {filename} processado: {len(result)} caracteres extraídos")
            return result
        except Exception as e:
            logger.error(f"Erro ao processar PDF {filename}: {e}")
            raise
    
    @staticmethod
    def process_csv(file_content: bytes, filename: str) -> str:
        """Extrai texto de CSV"""
        try:
            df = pd.read_csv(io.BytesIO(file_content))
            # Converte DataFrame para texto estruturado
            text = df.to_string(index=False)
            logger.info(f"CSV {filename} processado: {len(df)} linhas")
            return text
        except Exception as e:
            logger.error(f"Erro ao processar CSV {filename}: {e}")
            raise
    
    @staticmethod
    def process_excel(file_content: bytes, filename: str) -> str:
        """Extrai texto de Excel"""
        try:
            excel_file = io.BytesIO(file_content)
            df = pd.read_excel(excel_file, engine='openpyxl')
            text = df.to_string(index=False)
            logger.info(f"Excel {filename} processado: {len(df)} linhas")
            return text
        except Exception as e:
            logger.error(f"Erro ao processar Excel {filename}: {e}")
            raise
    
    @staticmethod
    def process_txt(file_content: bytes, filename: str) -> str:
        """Extrai texto de arquivo TXT"""
        try:
            text = file_content.decode('utf-8', errors='ignore')
            logger.info(f"TXT {filename} processado: {len(text)} caracteres")
            return text
        except Exception as e:
            logger.error(f"Erro ao processar TXT {filename}: {e}")
            raise
    
    @staticmethod
    def process_image(file_content: bytes, filename: str) -> str:
        """Extrai texto de imagem usando OCR"""
        try:
            image = Image.open(io.BytesIO(file_content))
            text = pytesseract.image_to_string(image, lang='por')
            logger.info(f"Imagem {filename} processada com OCR: {len(text)} caracteres extraídos")
            return text
        except Exception as e:
            logger.error(f"Erro ao processar imagem {filename} com OCR: {e}")
            raise
    
    @staticmethod
    def process_file(file_content: bytes, filename: str) -> str:
        """Processa arquivo baseado na extensão"""
        ext = filename.lower().split('.')[-1] if '.' in filename else ''
        
        processors = {
            'pdf': FileProcessor.process_pdf,
            'csv': FileProcessor.process_csv,
            'xlsx': FileProcessor.process_excel,
            'xls': FileProcessor.process_excel,
            'txt': FileProcessor.process_txt,
            'png': FileProcessor.process_image,
            'jpg': FileProcessor.process_image,
            'jpeg': FileProcessor.process_image,
        }
        
        processor = processors.get(ext)
        if not processor:
            raise ValueError(f"Formato não suportado: {ext}")
        
        return processor(file_content, filename)

