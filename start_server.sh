#!/bin/bash

# Script para iniciar el servidor Voice Agent en Linux/Mac

echo "🚀 Iniciando Voice Agent Server..."
echo ""

# Activar entorno virtual
source voice_venv/bin/activate

# Iniciar servidor en background
echo "📡 Iniciando FastAPI server en localhost:8000..."
python run.py &
SERVER_PID=$!

# Esperar a que el servidor inicie
sleep 3

# Iniciar túnel localhost.run
echo "🌐 Creando túnel público con localhost.run..."
echo "⚠️  Copia la URL que aparezca abajo y úsala como webhook_url"
echo ""
ssh -R 80:localhost:8000 localhost.run

# Cleanup al cerrar
trap "kill $SERVER_PID" EXIT
