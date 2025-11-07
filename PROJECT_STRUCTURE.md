# 📁 Estrutura do Projeto

```
chatbot/
├── api/                          # Backend Python (Litestar)
│   ├── config/                   # Configurações
│   │   ├── settings.py          # Variáveis de ambiente
│   │   └── logging_config.py    # Configuração de logs JSON
│   ├── db/                       # Banco de dados
│   │   ├── connection.py        # Pool de conexões asyncpg
│   │   ├── migrations.py        # Migrações automáticas
│   │   └── indexes.py           # Criação de índices vetoriais
│   ├── routes/                   # Endpoints da API
│   │   ├── health.py            # GET /health
│   │   ├── scrape.py            # POST /scrape
│   │   └── chat.py              # POST /chat
│   ├── services/                 # Lógica de negócio
│   │   ├── chat_service.py      # Processamento de chat
│   │   ├── llm_service.py       # Integração com Ollama
│   │   ├── scrape_service.py    # Serviço de scraping
│   │   └── vector_store.py      # Armazenamento e busca vetorial
│   ├── utils/                    # Utilitários
│   │   ├── embeddings.py        # Geração de embeddings
│   │   ├── file_processor.py    # Processamento de arquivos
│   │   ├── scraper.py           # Web scraping com Playwright
│   │   └── text_chunker.py      # Divisão de texto em chunks
│   ├── tests/                    # Testes automatizados
│   │   ├── test_health.py
│   │   ├── test_scrape.py
│   │   ├── test_chat.py
│   │   └── test_db.py
│   ├── logs/                     # Logs da aplicação (criado em runtime)
│   ├── main.py                   # Aplicação principal
│   ├── Dockerfile                # Container da API
│   ├── requirements.txt          # Dependências Python
│   └── pytest.ini               # Configuração de testes
│
├── n8n/                          # Workflows N8N
│   └── workflows/
│       ├── chat_workflow.json    # Workflow principal de chat
│       └── README.md             # Instruções de importação
│
├── scripts/                      # Scripts auxiliares
│   ├── init_ollama.sh           # Inicialização do Ollama
│   └── install_playwright.sh    # Instalação do Playwright
│
├── docker-compose.yml            # Orquestração de containers
├── .env.example                  # Exemplo de variáveis de ambiente
├── .gitignore                    # Arquivos ignorados pelo Git
├── .dockerignore                 # Arquivos ignorados no build
│
├── README.md                     # Documentação principal
├── QUICKSTART.md                 # Guia de início rápido
├── EXAMPLES.md                   # Exemplos de uso
└── PROJECT_STRUCTURE.md         # Este arquivo
```

## 🔄 Fluxo de Dados

### 1. Inicialização
```
docker-compose up
  ↓
PostgreSQL cria banco + extensão PGVector
  ↓
API executa migrações
  ↓
API verifica se banco está vazio
  ↓
Se vazio: executa scraping automático
```

### 2. Scraping
```
POST /scrape
  ↓
WebScraper.scrape_url() → texto
  ↓
TextChunker.chunk_text() → chunks
  ↓
EmbeddingGenerator.generate_embeddings() → vetores
  ↓
VectorStore.store_embeddings() → PostgreSQL
```

### 3. Chat
```
POST /chat (mensagem + arquivo opcional)
  ↓
FileProcessor.process_file() → texto (se arquivo)
  ↓
VectorStore.store_embeddings() → armazena arquivo
  ↓
VectorStore.search_similar() → busca contexto
  ↓
LLMService.generate_response() → resposta
  ↓
ChatService.save_history() → histórico
```

## 🗄️ Estrutura do Banco de Dados

### Tabela: embeddings
```sql
- id: SERIAL PRIMARY KEY
- content: TEXT (conteúdo do chunk)
- embedding: vector(384) (vetor de embedding)
- metadata: JSONB (metadados adicionais)
- created_at: TIMESTAMP
- source: VARCHAR (origem: scraping, arquivo, etc.)
- chunk_index: INTEGER
```

### Tabela: chat_history
```sql
- id: SERIAL PRIMARY KEY
- session_id: VARCHAR (ID da sessão)
- user_message: TEXT
- bot_response: TEXT
- sources: TEXT[] (fontes usadas)
- created_at: TIMESTAMP
```

## 🔌 Endpoints da API

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| GET | `/health` | Verifica saúde da API |
| POST | `/scrape` | Executa scraping e gera embeddings |
| POST | `/chat` | Chat com suporte a upload |

## 📦 Dependências Principais

### Backend
- **Litestar**: Framework web assíncrono
- **asyncpg**: Driver PostgreSQL assíncrono
- **LangChain**: Framework para LLMs
- **SentenceTransformers**: Modelos de embeddings
- **Playwright**: Web scraping
- **PyPDF2/pdfplumber**: Processamento de PDF
- **pandas**: Processamento de CSV/Excel
- **pytesseract**: OCR para imagens

### Infraestrutura
- **PostgreSQL + PGVector**: Banco vetorial
- **Ollama**: LLM local
- **N8N**: Interface de chat

## 🎯 Componentes Principais

### VectorStore
Gerencia armazenamento e busca vetorial no PostgreSQL.

### LLMService
Integração com Ollama para geração de respostas com contexto RAG.

### ChatService
Orquestra o fluxo completo de chat: processamento de arquivos, busca de contexto, geração de resposta.

### FileProcessor
Suporta múltiplos formatos: PDF, CSV, Excel, TXT, PNG, JPG (com OCR).

### WebScraper
Faz scraping de páginas web usando Playwright e BeautifulSoup.

