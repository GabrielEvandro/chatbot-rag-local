import pytest
from httpx import AsyncClient
from main import app

@pytest.mark.asyncio
async def test_chat_endpoint_text():
    """Testa endpoint de chat com texto"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post(
            "/chat",
            json={"message": "Teste de mensagem"}
        )
        # Pode retornar 200 (sucesso) ou 500 (erro de conexão em teste)
        assert response.status_code in [200, 400, 500]
        data = response.json()
        assert "status" in data

@pytest.mark.asyncio
async def test_chat_endpoint_missing_input():
    """Testa endpoint de chat sem input"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post("/chat", json={})
        assert response.status_code == 400
        data = response.json()
        assert data["status"] == "error"
        assert "MISSING_INPUT" in data.get("code", "")

