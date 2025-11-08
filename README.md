# Voice Agent POC 🎙️# Voice Agent POC 🎙️# Voice Agent POC 🎙️# Voice Agent POC 🎙️



Agente de voz IA para llamadas en español colombiano. Gestiona citas, consultas y ventas outbound.



[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/downloads/)Agente de voz IA para llamadas en español colombiano. Gestiona citas, consultas y ventas outbound.

[![FastAPI](https://img.shields.io/badge/FastAPI-0.104-green.svg)](https://fastapi.tiangolo.com/)



## ✨ Características

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/downloads/)Agente de voz IA para llamadas en español colombiano. Gestiona citas, consultas y ventas outbound.Agente de voz inteligente que atiende llamadas en español colombiano, gestiona citas y consulta pedidos usando LLMs y voces neuronales de Google Cloud.

- 🗣️ OpenAI TTS (Nova) - Voz natural en español colombiano

- 🧠 LLM híbrido: Groq (Llama 3.3 70B) + Gemini fallback[![FastAPI](https://img.shields.io/badge/FastAPI-0.104-green.svg)](https://fastapi.tiangolo.com/)

- 🇨🇴 Optimizado para modismos colombianos (mirá, dale, listo)

- 📞 Integración Twilio para llamadas entrantes/salientes

- 💼 Sistema de ventas outbound con AIDA persuasivo

- 📊 Logs estructurados con métricas de latencia y confianza## ✨ Características



## 🚀 Setup (Ubuntu/Linux)## Stack[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/downloads/)



### 1. Instalar dependencias del sistema- 🗣️ OpenAI TTS (Nova) - Voz natural con control de velocidad/volumen



```bash- 🧠 LLM híbrido: Groq (Llama 3.3 70B) + Gemini para casos complejos[![FastAPI](https://img.shields.io/badge/FastAPI-0.104-green.svg)](https://fastapi.tiangolo.com/)

sudo apt update

sudo apt install python3.11 python3.11-venv python3-pip git -y- 🇨🇴 Optimizado para español colombiano (mirá, dale, listo)

```

- 📞 Integración con Twilio para telefonía- FastAPI + Twilio[![License](https://img.shields.io/badge/License-Proprietary-red.svg)](LICENSE)

### 2. Clonar repositorio

- 💼 **Sistema de ventas outbound** - Llamadas persuasivas con IA

```bash

git clone https://github.com/gustavo1908salazar-code/voice-agent-poc.git- 📊 Logs estructurados y métricas LLM- LLMs: Groq (Llama 3.3 70B) / Gemini

cd voice-agent-poc

```



### 3. Crear entorno virtual## 🚀 Setup- TTS: OpenAI Nova / Google Cloud## ✨ Características



```bash

python3.11 -m venv voice_venv

source voice_venv/bin/activate### Requisitos- Python 3.11+

```



### 4. Instalar dependencias Python

- Python 3.11+- 🗣️ OpenAI TTS (Nova) - Voz natural con control de velocidad/volumen

```bash

pip install -r requirements.txt- Cuentas: [Twilio](https://www.twilio.com/), [Groq](https://console.groq.com/) (gratuita), [OpenAI](https://platform.openai.com/), [Google Cloud](https://console.cloud.google.com/)

```

## Setup- 🧠 LLM híbrido: Groq (Llama 3.3 70B) + Gemini para casos complejos

### 5. Configurar variables de entorno

### Instalación

```bash

cp .env.example .env- 🇨🇴 Optimizado para español colombiano (mirá, dale, listo)

nano .env

```**Windows:**



Completa las siguientes claves:```powershell```bash- 📞 Integración con Twilio para telefonía



```envgit clone https://github.com/gustavo1908salazar-code/voice-agent-poc.git

# APIs (obligatorias)

GROQ_API_KEY=gsk_xxxxxxxxxxxxxcd voice-agent-pocgit clone https://github.com/gustavo1908salazar-code/voice-agent-poc.git- � **Sistema de ventas outbound** - Llamadas persuasivas con IA

OPENAI_API_KEY=sk-xxxxxxxxxxxxx

TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxpython -m venv voice_venv

TWILIO_AUTH_TOKEN=xxxxxxxxxxxxx

TWILIO_PHONE_NUMBER=+1234567890.\voice_venv\Scripts\Activate.ps1cd voice-agent-poc- �📊 Logs estructurados y métricas LLM



# Google Cloud (opcional si usas TTS_PROVIDER=vertex)pip install -r requirements.txt

GEMINI_API_KEY=xxxxxxxxxxxxx

GOOGLE_CLOUD_PROJECT=your-project-id```python -m venv voice_venv

GOOGLE_APPLICATION_CREDENTIALS=data/credentials.json



# Configuración

TTS_PROVIDER=openai**Linux/Mac:**.\voice_venv\Scripts\Activate.ps1## 🚀 Setup

```

```bash

**Obtener credenciales:**

- Groq: https://console.groq.com/ (gratuito)git clone https://github.com/gustavo1908salazar-code/voice-agent-poc.gitpip install -r requirements.txt

- OpenAI: https://platform.openai.com/api-keys

- Twilio: https://www.twilio.com/consolecd voice-agent-poc



### 6. Ejecutar servidorpython3 -m venv voice_venv```### Requisitos



**Modo simple:**source voice_venv/bin/activate

```bash

python run.pypip install -r requirements.txt

```

```

**Con túnel automático (para desarrollo con Twilio):**

```bash**`.env`** (copia de `.env.example`):- Python 3.11+

chmod +x start_server.sh

./start_server.sh### Configurar Google Cloud (Opcional)

```

```env- Cuentas: [Twilio](https://www.twilio.com/), [Groq](https://console.groq.com/) (gratuita), [OpenAI](https://platform.openai.com/), [Google Cloud](https://console.cloud.google.com/)

Servidor disponible en: http://localhost:8000

```bash

### 7. Exponer webhooks (Desarrollo)

gcloud auth application-default loginGROQ_API_KEY=xxx

Para que Twilio pueda comunicarse con tu servidor local:

gcloud services enable texttospeech.googleapis.com speech.googleapis.com aiplatform.googleapis.com

```bash

ssh -R 80:127.0.0.1:8000 nokey@localhost.run```OPENAI_API_KEY=xxx### Instalación

```



Copia la URL generada (ej: `https://abc123.lhr.life`) y configúrala en la consola de Twilio:

- **A call comes in**: `https://tu-url.lhr.life/api/v1/voice/incoming`### Variables de EntornoGEMINI_API_KEY=xxx



## 🏗️ Arquitectura



```Copia `.env.example` a `.env` y completa:TWILIO_ACCOUNT_SID=xxx```bash

Cliente ──▶ Twilio ──▶ FastAPI ──▶ Groq (Llama 3.3 70B)

   ▲          │          │                │

   │          │          ▼                ▼

   └──────────┴───── OpenAI TTS ──── Gemini (fallback)```envTWILIO_AUTH_TOKEN=xxxgit clone https://github.com/gustavo1908salazar-code/voice-agent-poc.git

```

GEMINI_API_KEY=your_key

## 📁 Estructura del proyecto

GOOGLE_CLOUD_PROJECT=your-project-idTWILIO_PHONE_NUMBER=+xxxcd voice-agent-poc

```

voice-agent-poc/GOOGLE_APPLICATION_CREDENTIALS=data/credentials.json

├── src/

│   ├── agents/GROQ_API_KEY=your_keyTTS_PROVIDER=openaipython -m venv voice_venv

│   │   ├── voice_agent.py          # Lógica conversacional principal

│   │   └── sales_agent.py          # Agente de ventas con AIDAOPENAI_API_KEY=your_key

│   ├── api/

│   │   ├── twilio_routes.py        # Webhooks para llamadas entrantesTTS_PROVIDER=openai  # openai o vertex```.\voice_venv\Scripts\Activate.ps1  # Windows

│   │   └── sales_routes.py         # Endpoints de ventas outbound

│   ├── integrations/TWILIO_ACCOUNT_SID=your_sid

│   │   ├── llm_client.py           # Cliente híbrido Groq/Gemini

│   │   ├── openai_speech_service.py # TTS con OpenAI NovaTWILIO_AUTH_TOKEN=your_tokenpip install -r requirements.txt

│   │   ├── lead_manager.py         # Gestión de leads/prospectos

│   │   └── product_manager.py      # Catálogo de productosTWILIO_PHONE_NUMBER=+1234567890

│   └── services/

│       ├── outbound_call_service.py # Llamadas salientes Twilio```**Google Cloud** (opcional si usas Vertex):```

│       └── reminder_service.py     # Recordatorios automáticos

├── data/

│   ├── leads.json                  # Base de datos de leads

│   ├── products.json               # Catálogo de productos### Ejecutar```bash

│   └── appointments.json           # Citas agendadas

├── logs/

│   ├── app.log                     # Logs generales

│   └── calls.jsonl                 # Logs estructurados de llamadas**Windows:**gcloud auth application-default login### Configurar Google Cloud

├── config/

│   └── settings.py                 # Configuración centralizada```powershell

├── run.py                          # Punto de entrada

├── start_server.sh                 # Script de inicio con túnel (Linux)python run.py```

├── requirements.txt                # Dependencias Python

└── README.md# O con túnel automático:

```

.\start_server.bat```bash

## 🧪 Probar el sistema

```

### Chat sin voz (API REST)

## Ejecutargcloud auth application-default login

```bash

curl -X POST http://localhost:8000/api/v1/chat \**Linux/Mac:**

  -H "Content-Type: application/json" \

  -d '{"message": "¿Cuáles son los horarios?"}'```bashgcloud services enable texttospeech.googleapis.com speech.googleapis.com aiplatform.googleapis.com

```

python run.py

### Llamada de ventas outbound

# O con túnel automático:```bash```

```bash

# Crear un lead primero (o usar LEAD-001 de ejemplo)chmod +x start_server.sh

curl -X POST "http://localhost:8000/api/v1/sales/start-call?lead_id=LEAD-001&product_id=PROD-001&webhook_url=https://tu-tunel.lhr.life"

```./start_server.shpython run.py  # http://localhost:8000



### Estadísticas de ventas```



```bash```### Variables de Entorno

curl http://localhost:8000/api/v1/sales/stats | jq

```Servidor: http://localhost:8000



### Probar generación de voz



```bash### Exponer para Twilio (Desarrollo)

curl "http://localhost:8000/api/v1/tts/demo?text=Hola%20desde%20Colombia" -o prueba.mp3

mpv prueba.mp3**Exponer webhooks**:Copia `.env.example` a `.env` y completa:

```

```bash

## 📊 Ver logs en tiempo real

ssh -R 80:127.0.0.1:8000 nokey@localhost.run```bash

```bash

# Logs estructurados de llamadas (JSON Lines)# Configura webhook en Twilio: https://TU_URL/api/v1/voice/incoming

tail -f logs/calls.jsonl | jq

```ssh -R 80:127.0.0.1:8000 nokey@localhost.run```env

# Logs generales de la aplicación

tail -f logs/app.log

```

## 🏗️ Arquitectura# Configura URL en Twilio webhookGEMINI_API_KEY=your_key

## 🛠️ Comandos útiles



```bash

# Activar entorno virtual``````GOOGLE_CLOUD_PROJECT=your-project-id

source voice_venv/bin/activate

Usuario ──▶ Twilio ──▶ FastAPI ──▶ Groq LLM

# Desactivar entorno virtual

deactivate  ▲           │          │            │GOOGLE_APPLICATION_CREDENTIALS=data/credentials.json



# Actualizar dependencias  │           │          ▼            ▼

pip install -r requirements.txt --upgrade

  └───────────┴────── OpenAI ──── Gemini (fallback)## EndpointsGROQ_API_KEY=your_key

# Ver documentación interactiva (Swagger)

# Navega a: http://localhost:8000/docs                      TTS Nova



# Reiniciar servidor con auto-reload```OPENAI_API_KEY=your_key

uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload

```



## ☁️ Deploy en producción (Google Cloud Run)## 📁 Estructura**Chat sin voz**:TTS_PROVIDER=openai  # openai o vertex



```bash

# Instalar Google Cloud SDK

curl https://sdk.cloud.google.com | bash``````bashTWILIO_ACCOUNT_SID=your_sid

exec -l $SHELL

gcloud initsrc/



# Autenticar├── agents/voice_agent.py       # Lógica conversacionalcurl -X POST http://localhost:8000/api/v1/chat \TWILIO_AUTH_TOKEN=your_token

gcloud auth login

├── api/

# Deploy

gcloud run deploy voice-agent-api \│   ├── twilio_routes.py        # Webhooks Twilio  -H "Content-Type: application/json" \TWILIO_PHONE_NUMBER=+1234567890

  --source . \

  --region us-central1 \│   ├── sales_routes.py         # Sistema de ventas outbound

  --memory 1Gi \

  --set-env-vars TTS_PROVIDER=openai \│   └── vertex_voice_routes.py  # Testing TTS  -d '{"message": "horarios"}'```

  --allow-unauthenticated

```├── integrations/



Actualiza el webhook de Twilio con la URL de Cloud Run.│   ├── llm_client.py           # Cliente híbrido Groq/Gemini```



## ⚙️ Configuración avanzada│   ├── openai_speech_service.py # OpenAI TTS (Nova)



### Cambiar proveedor de TTS│   ├── vertex_speech_service.py # Google Cloud TTS (alternativa)### Ejecutar



Edita `.env`:│   ├── lead_manager.py         # Gestión de leads

```env

TTS_PROVIDER=openai  # o 'vertex' para Google Cloud TTS│   └── product_manager.py      # Catálogo de productos**Llamada saliente**:

```

└── services/

### Ajustar velocidad y volumen de voz

    ├── reminder_service.py     # Recordatorios automáticos```bash```bash

Edita `src/integrations/openai_speech_service.py`:

    └── outbound_call_service.py # Llamadas salientes

```python

self.default_speed = 0.85  # 0.25 a 4.0 (más bajo = más lento)```curl -X POST "http://localhost:8000/api/v1/sales/start-call?lead_id=LEAD-001&product_id=PROD-001"python run.py  # http://localhost:8000

self.volume_boost_db = 12  # Ganancia en dB (más alto = más fuerte)

```



### Personalizar horarios de atención## 🧪 Testing``````



Edita `config/settings.py`:



```python```bash

business_hours = {

    "lunes_viernes": "8:00 AM - 6:00 PM",# API sin voz

    "sabados": "9:00 AM - 1:00 PM",

    "domingos": "Cerrado"curl -X POST http://localhost:8000/api/v1/chat \**Stats**:### Exponer para Twilio (Desarrollo)

}

```  -H "Content-Type: application/json" \



### Cambiar modelo LLM  -d '{"message": "¿Cuáles son los horarios?"}'```bash



Edita `.env`:

```env

LLM_PROVIDER=groq  # o 'gemini'# Llamada de ventas outboundcurl http://localhost:8000/api/v1/sales/stats```bash

```

curl -X POST "http://localhost:8000/api/v1/sales/start-call?lead_id=LEAD-001&product_id=PROD-001&webhook_url=https://tu-tunel.lhr.life"

## 🐛 Solución de problemas

```ssh -R 80:127.0.0.1:8000 nokey@localhost.run

**Error: `ModuleNotFoundError`**

```bash# Estadísticas de ventas

pip install -r requirements.txt

```curl http://localhost:8000/api/v1/sales/stats | jq# Configura webhook en Twilio: https://TU_URL/api/v1/voice/incoming



**Error: Twilio webhook falla**

- Verifica que el túnel (`localhost.run`) esté activo

- Confirma que la URL del webhook termina en `/api/v1/voice/incoming`# Probar voz## Configuración```

- Revisa logs: `tail -f logs/app.log`

curl http://localhost:8000/api/v1/tts/demo?text=Hola -o test.mp3

**Error: Llamadas salen en inglés**

- Verifica `TTS_PROVIDER=openai` en `.env````

- Confirma que `src/integrations/openai_speech_service.py` tiene `_normalize_for_spanish()` activo



**Voz muy rápida o baja**

- Ajusta `default_speed` (0.85 recomendado) y `volume_boost_db` (12 recomendado)## 📊 Logs- **TTS**: `.env` → `TTS_PROVIDER=openai|vertex`## 🏗️ Arquitectura



## 📝 Licencia



**Propietaria** - Uso exclusivo del equipo autorizado. Ver [LICENCIA](LICENCIA).```bash- **Velocidad/Volumen**: `src/integrations/openai_speech_service.py`



⚠️ Este código NO es open source.tail -f logs/calls.jsonl | jq  # Logs estructurados con intent/confidence/latency



---```- **Horarios**: `config/settings.py````



Hecho con ❤️ en Colombia 🇨🇴


## ☁️ Deploy Google Cloud RunUsuario ──▶ Twilio ──▶ FastAPI ──▶ Groq LLM



```bash## Logs  ▲           │          │            │

gcloud run deploy voice-agent-api --source . --region us-central1 --memory 1Gi

```  │           │          ▼            ▼



## ⚙️ Configuración```bash  └───────────┴────── OpenAI ──── Gemini (fallback)



- **TTS**: `.env` → `TTS_PROVIDER=openai|vertex`tail -f logs/calls.jsonl | jq                      TTS Nova

- **Velocidad/Volumen**: `src/integrations/openai_speech_service.py` → `default_speed`, `volume_boost_db`

- **Horarios**: `config/settings.py` → `business_hours```````



## 📝 Licencia



**Propietaria** - Uso exclusivo del equipo autorizado. Ver [LICENCIA](LICENCIA).## Deploy## 📁 Estructura



---



Hecho con ❤️ en Colombia 🇨🇴```bash```


gcloud run deploy voice-agent --source . --region us-central1src/

```├── agents/voice_agent.py       # Lógica conversacional

├── api/

---│   ├── twilio_routes.py        # Webhooks Twilio

│   └── vertex_voice_routes.py  # Testing TTS

🇨🇴 Hecho en Colombia├── integrations/

│   ├── llm_client.py           # Cliente híbrido Groq/Gemini
│   ├── openai_speech_service.py # OpenAI TTS (Nova)
│   ├── vertex_speech_service.py # Google Cloud TTS (alternativa)
│   └── appointment_storage.py  # Gestión de citas
└── services/reminder_service.py # Recordatorios automáticos
```

## 🧪 Testing

```bash
# API sin voz
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "¿Cuáles son los horarios?"}'

# Llamada de ventas outbound (requiere lead creado)
curl -X POST "http://localhost:8000/api/v1/sales/start-call?lead_id=LEAD-001&product_id=PROD-001"

# Métricas LLM
curl http://localhost:8000/api/v1/llm-stats | jq

# Estadísticas de ventas
curl http://localhost:8000/api/v1/sales/stats | jq

# Probar voz
curl http://localhost:8000/api/v1/tts/demo?text=Hola -o test.mp3
```

**Sistema de ventas**: Ver [docs/SALES_SYSTEM.md](docs/SALES_SYSTEM.md) para guía completa

## 📊 Logs

```bash
tail -f logs/calls.jsonl | jq  # Logs estructurados con intent/confidence/latency
```

## ☁️ Deploy Google Cloud Run

```bash
gcloud run deploy voice-agent-api --source . --region us-central1 --memory 1Gi
```

## ⚙️ Configuración

**Cambiar TTS**: Edita `.env` → `TTS_PROVIDER=openai` o `vertex`

**Ajustar velocidad/volumen**: `src/integrations/openai_speech_service.py` → `default_speed`, `volume_boost_db`, `speed_map`

**Horarios**: `config/settings.py` → `business_hours`

## 📝 Licencia

**Propietaria** - Uso exclusivo del equipo autorizado. Ver [LICENCIA](LICENCIA).

⚠️ Este código NO es open source.

---

Hecho con ❤️ en Colombia 🇨🇴