# Voice Agent POC 🎙️

Agente de voz inteligente que atiende llamadas en español colombiano, gestiona citas y consulta pedidos usando LLMs y voces neuronales de Google Cloud.

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104-green.svg)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/License-Proprietary-red.svg)](LICENSE)

## ✨ Características

- 🗣️ OpenAI TTS (Nova) - Voz natural con control de velocidad/volumen
- 🧠 LLM híbrido: Groq (Llama 3.3 70B) + Gemini para casos complejos
- 🇨🇴 Optimizado para español colombiano (mirá, dale, listo)
- 📞 Integración con Twilio para telefonía
- 📊 Logs estructurados y métricas LLM

## 🚀 Setup

### Requisitos

- Python 3.11+
- Cuentas: [Twilio](https://www.twilio.com/), [Groq](https://console.groq.com/) (gratuita), [OpenAI](https://platform.openai.com/), [Google Cloud](https://console.cloud.google.com/)

### Instalación

```bash
git clone https://github.com/gustavo1908salazar-code/voice-agent-poc.git
cd voice-agent-poc
python -m venv voice_venv
.\voice_venv\Scripts\Activate.ps1  # Windows
pip install -r requirements.txt
```

### Configurar Google Cloud

```bash
gcloud auth application-default login
gcloud services enable texttospeech.googleapis.com speech.googleapis.com aiplatform.googleapis.com
```

### Variables de Entorno

Copia `.env.example` a `.env` y completa:

```env
GEMINI_API_KEY=your_key
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_APPLICATION_CREDENTIALS=data/credentials.json
GROQ_API_KEY=your_key
OPENAI_API_KEY=your_key
TTS_PROVIDER=openai  # openai o vertex
TWILIO_ACCOUNT_SID=your_sid
TWILIO_AUTH_TOKEN=your_token
TWILIO_PHONE_NUMBER=+1234567890
```

### Ejecutar

```bash
python run.py  # http://localhost:8000
```

### Exponer para Twilio (Desarrollo)

```bash
ssh -R 80:127.0.0.1:8000 nokey@localhost.run
# Configura webhook en Twilio: https://TU_URL/api/v1/voice/incoming
```

## 🏗️ Arquitectura

```
Usuario ──▶ Twilio ──▶ FastAPI ──▶ Groq LLM
  ▲           │          │            │
  │           │          ▼            ▼
  └───────────┴────── OpenAI ──── Gemini (fallback)
                      TTS Nova
```

## 📁 Estructura

```
src/
├── agents/voice_agent.py       # Lógica conversacional
├── api/
│   ├── twilio_routes.py        # Webhooks Twilio
│   └── vertex_voice_routes.py  # Testing TTS
├── integrations/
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

# Métricas LLM
curl http://localhost:8000/api/v1/llm-stats | jq

# Probar voz
curl http://localhost:8000/api/v1/tts/demo?text=Hola -o test.mp3
```

**Llamada real**: Ejecuta servidor + túnel → Configura webhook Twilio → Llama y di "Quiero agendar una cita"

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