# Chatbot RAG Local

Sistema completo de chatbot com RAG (Retrieval-Augmented Generation) executando 100% localmente, utilizando N8N, Python (Litestar), LangChain, Ollama e PostgreSQL com PGVector.

## 🏗️ Arquitetura

```
┌─────────┐      ┌─────────┐      ┌─────────┐
│   N8N   │─────▶│   API   │─────▶│ Postgres│
│ (Chat)  │      │(Litestar)│      │(PGVector)│
└─────────┘      └─────────┘      └─────────┘
                        │
                        ▼
                  ┌─────────┐
                  │ Ollama  │
                  │  (LLM)  │
                  └─────────┘
```

![Diagrama de Arquitetura do Sistema](arquitetura.png)

### Componentes

- **N8N**: Interface visual de chat e workflow automation
- **API (Litestar)**: Backend Python com endpoints para chat e scraping
- **PostgreSQL + PGVector**: Banco de dados vetorial para armazenar embeddings
- **Ollama**: LLM local (Llama 3, Mistral ou Phi3)

## 🚀 Como Subir o Ambiente

### Pré-requisitos

- Docker e Docker Compose instalados
- Pelo menos 8GB de RAM disponível

### Passos Rápidos

1. **Navegue até o diretório do projeto:**
```bash
cd /Users/gabrielevandro/chatbot
```

2. **Crie o arquivo `.env`** (ou copie de `.env.example` se existir):
```bash
cat > .env << EOF
SCRAPE_URL=https://pt.wikipedia.org/wiki/Inteligência_artificial
DB_URL=postgresql://chatbot_user:chatbot_pass@postgres:5432/chatbot_db
OLLAMA_URL=http://ollama:11434
OLLAMA_MODEL=phi3
LOG_LEVEL=INFO
EOF
```

3. **Suba todos os serviços:**
```bash
docker-compose up -d
```

4. **Aguarde a inicialização completa** (pode levar alguns minutos na primeira vez):
   - PostgreSQL criará o banco e extensão PGVector
   - Ollama baixará o modelo LLM (na primeira execução)
   - API executará scraping automático se o banco estiver vazio

5. **Baixe o modelo tinyllama** (necessário na primeira vez):
```bash
docker exec chatbot_ollama ollama pull tinyllama
```

6. **Teste se está funcionando:**
```bash
curl http://localhost:8000/health
```

7. **Teste o chat:**
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "O que é inteligência artificial?"}'
```


### Acessos

- **N8N**: http://localhost:5678
- **API**: http://localhost:8000
- **PostgreSQL**: localhost:5432
- **Ollama**: http://localhost:11434

## 📋 Endpoints da API

### GET /health
Verifica saúde da API e conexão com banco.

**Resposta:**
```json
{
  "status": "healthy",
  "database": "connected"
}
```

### POST /scrape
Executa scraping da URL configurada e gera embeddings.

**Resposta:**
```json
{
  "status": "success",
  "embeddings_created": 150,
  "message": "Scraping concluído com sucesso"
}
```

### POST /chat
Envia mensagem para o chatbot com suporte a upload de arquivos.

**Body (JSON ou form-data):**
- `message` (string): Pergunta do usuário
- `file` (opcional): Arquivo (PDF, CSV, Excel, TXT, PNG, JPG)
- `session_id` (opcional): ID da sessão para manter contexto

**Exemplo JSON:**
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "O que é inteligência artificial?",
    "session_id": "user123"
  }'
```

**Exemplo com arquivo (multipart/form-data):**
```bash
curl -X POST http://localhost:8000/chat \
  -F "message=Analise este documento" \
  -F "file=@documento.pdf" \
  -F "session_id=user123"
```

**Resposta:**
```json
{
  "status": "success",
  "response": "Resposta do chatbot...",
  "session_id": "abc123",
  "sources": ["documento1.pdf", "scraping"],
  "history": [
    {
      "user": "Pergunta do usuário",
      "bot": "Resposta do bot",
      "sources": ["fonte1"],
      "timestamp": "2024-01-01T00:00:00"
    }
  ]
}
```

## 🔧 Configuração

### Variáveis de Ambiente

Edite o arquivo `.env`:

- `SCRAPE_URL`: URL para scraping inicial (padrão: Wikipedia sobre IA)
- `DB_URL`: String de conexão PostgreSQL
- `OLLAMA_URL`: URL do serviço Ollama
- `LOG_LEVEL`: Nível de log (DEBUG, INFO, WARNING, ERROR)

### Modelos Ollama

Por padrão, o sistema usa `phi3` (modelo leve, ~2.7GB). Para usar outro modelo:

1. Baixe o modelo desejado:
```bash
# Modelos leves recomendados:
docker exec chatbot_ollama ollama pull tinyllama        # ~2.7GB (padrão)
docker exec chatbot_ollama ollama pull mistral:7b # ~4.1GB
docker exec chatbot_ollama ollama pull llama3:8b # ~4.7GB

# Modelos maiores (requerem mais RAM):
docker exec chatbot_ollama ollama pull llama3      # ~4.7GB
docker exec chatbot_ollama ollama pull mistral    # ~4.1GB
```

2. Configure o modelo via variável de ambiente no `.env`:
```bash
OLLAMA_MODEL=tinyllama
```

Ou edite `api/config/settings.py` para alterar o modelo padrão.

## 📝 Formatos Suportados

- **PDF**: Extração de texto com PyPDF2/pdfplumber
- **CSV/Excel**: Leitura com pandas
- **TXT**: Leitura direta
- **Imagens (PNG/JPG)**: OCR com Tesseract

## 🐛 Troubleshooting

### Erro de conexão com banco
- Verifique se o PostgreSQL está rodando: `docker-compose ps`
- Aguarde o healthcheck: `docker-compose logs postgres`

### Ollama não responde
- Verifique se o modelo foi baixado: `docker exec chatbot_ollama ollama list`
- Baixe manualmente: `docker exec chatbot_ollama ollama pull phi3`

### Logs não aparecem
- Verifique permissões do diretório `api/logs`
- Consulte logs do container: `docker-compose logs api`
- Logs são salvos em JSON em `api/logs/app.log`

### Erro ao processar arquivo
- Verifique se o formato é suportado (PDF, CSV, Excel, TXT, PNG, JPG)
- Para OCR, verifique se Tesseract está instalado: `docker exec chatbot_api tesseract --version`
- Consulte logs detalhados: `docker-compose logs api | grep -i error`

### Playwright não funciona
- Instale navegadores: `docker exec chatbot_api python -m playwright install chromium`
- Verifique se há espaço em disco suficiente

## 🧪 Testes

### Executar Testes

```bash
# Entrar no container da API
docker exec -it chatbot_api bash

# Executar testes
pytest tests/ -v

# Executar teste específico
pytest tests/test_health.py -v
```

### Testes Disponíveis

- `test_health.py`: Testa endpoint de saúde e conexão com banco
- `test_scrape.py`: Testa endpoint de scraping
- `test_chat.py`: Testa endpoint de chat
- `test_db.py`: Testa conexão e extensão PGVector

## 📚 Próximos Passos

1. **Inicializar Ollama** (primeira vez):
```bash
chmod +x scripts/init_ollama.sh
./scripts/init_ollama.sh
```

2. **Configure o workflow N8N**:
   - Acesse http://localhost:5678
   - Importe o workflow de `n8n/workflows/chat_workflow.json`
   - Ative o workflow

3. **Teste o endpoint `/scrape`**:
```bash
curl -X POST http://localhost:8000/scrape
```

4. **Teste o chat via API**:
```bash
# Mensagem simples
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "O que é inteligência artificial?"}'

# Com arquivo
curl -X POST http://localhost:8000/chat \
  -F "message=Analise este documento" \
  -F "file=@documento.pdf"
```

5. **Teste via N8N**:
   - Use a interface web do N8N
   - Envie mensagens e arquivos através do workflow

