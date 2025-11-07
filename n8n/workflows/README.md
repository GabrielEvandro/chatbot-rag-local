# Workflows N8N

## Como importar o workflow

1. Acesse o N8N em http://localhost:5678
2. Faça login (admin/admin123)
3. Clique em "Workflows" no menu lateral
4. Clique em "Import from File"
5. Selecione o arquivo `chat_workflow.json`
6. O workflow será importado e estará pronto para uso

## Configuração do Workflow

O workflow `chat_workflow.json` contém:

- **Webhook Trigger**: Recebe requisições HTTP
- **Verificações**: Valida se há mensagem ou arquivo
- **API Chat**: Envia requisição para a API Python
- **Responder**: Retorna resposta formatada

### Endpoints do Webhook

Após importar, o N8N gerará uma URL de webhook. Use essa URL para:

- Enviar mensagens de texto
- Enviar arquivos para análise
- Manter contexto com session_id

### Exemplo de uso

```bash
# Enviar mensagem
curl -X POST http://localhost:5678/webhook/chatbot-rag \
  -H "Content-Type: application/json" \
  -d '{"message": "O que é inteligência artificial?", "session_id": "user123"}'

# Enviar arquivo
curl -X POST http://localhost:5678/webhook/chatbot-rag \
  -F "file=@documento.pdf" \
  -F "message=Analise este documento" \
  -F "session_id=user123"
```

