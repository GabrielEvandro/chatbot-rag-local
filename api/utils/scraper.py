import logging
import re
from bs4 import BeautifulSoup
from playwright.async_api import async_playwright
from config.settings import settings

logger = logging.getLogger(__name__)

class WebScraper:
    @staticmethod
    async def scrape_url(url: str = None) -> str:
        """Faz scraping de uma URL e retorna texto limpo"""
        target_url = url or settings.SCRAPE_URL
        
        try:
            logger.info(f"Iniciando scraping de {target_url}")
            
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                page = await browser.new_page()
                await page.goto(target_url, wait_until="networkidle")
                
                # Aguarda conteúdo carregar
                await page.wait_for_timeout(2000)
                
                # Obtém HTML
                html = await page.content()
                await browser.close()
            
            # Limpa o HTML
            soup = BeautifulSoup(html, 'html.parser')
            
            # Remove scripts, styles, menus, etc.
            for element in soup(['script', 'style', 'nav', 'header', 'footer', 'aside', 'noscript']):
                element.decompose()
            
            # Extrai texto
            text = soup.get_text(separator='\n', strip=True)
            
            # Limpa espaços em branco excessivos
            text = re.sub(r'\n\s*\n\s*\n+', '\n\n', text)
            text = re.sub(r' +', ' ', text)
            
            logger.info(f"Scraping concluído: {len(text)} caracteres extraídos")
            return text
            
        except Exception as e:
            logger.error(f"Erro ao fazer scraping de {target_url}: {e}")
            raise

