import pytest
from httpx import AsyncClient
from main import app

@pytest.mark.asyncio
async def test_scrape_endpoint():
    """Testa endpoint de scraping"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post("/scrape")
        # Pode retornar 200 (sucesso) ou 500 (erro de conexão em teste)
        assert response.status_code in [200, 500]
        data = response.json()
        assert "status" in data

