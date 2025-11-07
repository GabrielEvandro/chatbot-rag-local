#!/bin/bash
# Script para instalar navegadores do Playwright

echo "Instalando navegadores do Playwright..."
python -m playwright install chromium
python -m playwright install-deps chromium

echo "Playwright instalado com sucesso!"

