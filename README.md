# Voice Agent POC 🎙️# Voice Agent POC 🎙️



Agente de voz IA para llamadas en español colombiano. Gestiona citas, consultas y ventas outbound.Agente de voz inteligente que atiende llamadas en español colombiano, gestiona citas y consulta pedidos usando LLMs y voces neuronales de Google Cloud.



## Stack[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/downloads/)

[![FastAPI](https://img.shields.io/badge/FastAPI-0.104-green.svg)](https://fastapi.tiangolo.com/)

- FastAPI + Twilio[![License](https://img.shields.io/badge/License-Proprietary-red.svg)](LICENSE)

- LLMs: Groq (Llama 3.3 70B) / Gemini

- TTS: OpenAI Nova / Google Cloud## ✨ Características

- Python 3.11+

- 🗣️ OpenAI TTS (Nova) - Voz natural con control de velocidad/volumen

## Setup- 🧠 LLM híbrido: Groq (Llama 3.3 70B) + Gemini para casos complejos

- 🇨🇴 Optimizado para español colombiano (mirá, dale, listo)

```bash- 📞 Integración con Twilio para telefonía

git clone https://github.com/gustavo1908salazar-code/voice-agent-poc.git- � **Sistema de ventas outbound** - Llamadas persuasivas con IA

cd voice-agent-poc- �📊 Logs estructurados y métricas LLM

python -m venv voice_venv

.\voice_venv\Scripts\Activate.ps1## 🚀 Setup

pip install -r requirements.txt

```### Requisitos



**`.env`** (copia de `.env.example`):- Python 3.11+

```env- Cuentas: [Twilio](https://www.twilio.com/), [Groq](https://console.groq.com/) (gratuita), [OpenAI](https://platform.openai.com/), [Google Cloud](https://console.cloud.google.com/)

GROQ_API_KEY=xxx

OPENAI_API_KEY=xxx### Instalación

GEMINI_API_KEY=xxx

TWILIO_ACCOUNT_SID=xxx```bash

TWILIO_AUTH_TOKEN=xxxgit clone https://github.com/gustavo1908salazar-code/voice-agent-poc.git

TWILIO_PHONE_NUMBER=+xxxcd voice-agent-poc

TTS_PROVIDER=openaipython -m venv voice_venv

```.\voice_venv\Scripts\Activate.ps1  # Windows

pip install -r requirements.txt

**Google Cloud** (opcional si usas Vertex):```

```bash

gcloud auth application-default login### Configurar Google Cloud

```

```bash

## Ejecutargcloud auth application-default login

gcloud services enable texttospeech.googleapis.com speech.googleapis.com aiplatform.googleapis.com

```bash```

python run.py  # http://localhost:8000

```### Variables de Entorno



**Exponer webhooks**:Copia `.env.example` a `.env` y completa:

```bash

ssh -R 80:127.0.0.1:8000 nokey@localhost.run```env

# Configura URL en Twilio webhookGEMINI_API_KEY=your_key

```GOOGLE_CLOUD_PROJECT=your-project-id

GOOGLE_APPLICATION_CREDENTIALS=data/credentials.json

## EndpointsGROQ_API_KEY=your_key

OPENAI_API_KEY=your_key

**Chat sin voz**:TTS_PROVIDER=openai  # openai o vertex

```bashTWILIO_ACCOUNT_SID=your_sid

curl -X POST http://localhost:8000/api/v1/chat \TWILIO_AUTH_TOKEN=your_token

  -H "Content-Type: application/json" \TWILIO_PHONE_NUMBER=+1234567890

  -d '{"message": "horarios"}'```

```

### Ejecutar

**Llamada saliente**:

```bash```bash

curl -X POST "http://localhost:8000/api/v1/sales/start-call?lead_id=LEAD-001&product_id=PROD-001"python run.py  # http://localhost:8000

``````



**Stats**:### Exponer para Twilio (Desarrollo)

```bash

curl http://localhost:8000/api/v1/sales/stats```bash

```ssh -R 80:127.0.0.1:8000 nokey@localhost.run

# Configura webhook en Twilio: https://TU_URL/api/v1/voice/incoming

## Configuración```



- **TTS**: `.env` → `TTS_PROVIDER=openai|vertex`## 🏗️ Arquitectura

- **Velocidad/Volumen**: `src/integrations/openai_speech_service.py`

- **Horarios**: `config/settings.py````

Usuario ──▶ Twilio ──▶ FastAPI ──▶ Groq LLM

## Logs  ▲           │          │            │

  │           │          ▼            ▼

```bash  └───────────┴────── OpenAI ──── Gemini (fallback)

tail -f logs/calls.jsonl | jq                      TTS Nova

``````



## Deploy## 📁 Estructura



```bash```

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