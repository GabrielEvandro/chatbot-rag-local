#!/bin/bash
# Script para inicializar modelos no Ollama

echo "Aguardando Ollama estar pronto..."
sleep 10

echo "Verificando modelos disponíveis..."
docker exec chatbot_ollama ollama list

echo "Baixando modelo phi3 (modelo leve, pode levar alguns minutos)..."
docker exec chatbot_ollama ollama pull phi3

echo "Modelos disponíveis:"
docker exec chatbot_ollama ollama list

echo "Ollama inicializado com sucesso!"

