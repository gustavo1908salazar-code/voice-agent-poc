# VoxAI - Voice Agent with Conversational AI

Sistema de agente de voz inteligente que automatiza atención telefónica al cliente usando IA conversacional. Atiende consultas, agenda citas y hace llamadas proactivas de recordatorio.

## 🎯 Características Principales

- **Conversación Natural**: Interacción fluida en español colombiano sin menús de botones
- **Multi-Intent**: Maneja consultas de horarios, estado de pedidos, agendamiento y cancelación de citas
- **ASR/TTS Integrado**: Reconocimiento y síntesis de voz con Twilio + Amazon Polly
- **IA Multi-Proveedor**: Groq (Llama 3.3) como principal, Gemini como respaldo
- **Recordatorios Proactivos**: Llamadas automáticas 2 días antes de citas agendadas
- **APIs REST**: Integración fácil con CRMs existentes
- **Observabilidad Completa**: Logs estructurados en JSON para analítica

## 🏗️ Arquitectura
```
Usuario → Twilio → FastAPI Backend → Groq/Gemini → Integración CRM
                         ↓
                  Logs + Analytics
```

## 📋 Requisitos Previos

- Python 3.11+
- Cuenta de Twilio (con créditos)
- API Key de Groq (gratuita)
- API Key de Gemini (opcional, respaldo)
- Cuenta de Google Cloud (para deploy en Cloud Run)

## 🚀 Instalación Local

### 1. Clonar el repositorio
```bash
git clone <repo-url>
cd voice-agent-poc
```

### 2. Crear entorno virtual

**Windows (PowerShell):**
```powershell
python -m venv voice_venv
.\voice_venv\Scripts\Activate.ps1
```

**Linux/Mac:**
```bash
python -m venv voice_venv
source voice_venv/bin/activate
```

### 3. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno

Crea un archivo `.env` en la raíz:
```env
# API Keys
GEMINI_API_KEY=tu_gemini_api_key
GROQ_API_KEY=tu_groq_api_key

# Twilio Configuration
TWILIO_ACCOUNT_SID=tu_account_sid
TWILIO_AUTH_TOKEN=tu_auth_token
TWILIO_PHONE_NUMBER=+1XXXXXXXXXX
```

### 5. Ejecutar servidor local
```bash
python run.py
```

El servidor estará disponible en `http://localhost:8000`

Documentación interactiva: `http://localhost:8000/docs`

## 🌐 Configuración con Túnel (Desarrollo)

Para recibir llamadas de Twilio, necesitas exponer tu localhost:

### Opción A: localhost.run
```bash
ssh -R 80:127.0.0.1:8000 nokey@localhost.run
```

### Opción B: ngrok
```bash
ngrok http 8000
```

Copia la URL pública y configúrala en Twilio:
1. Ve a: https://console.twilio.com/us1/develop/phone-numbers/manage/incoming
2. Selecciona tu número
3. En "A CALL COMES IN", configura:
   - Webhook: `https://TU_URL/api/v1/voice/incoming`
   - HTTP: POST

## ☁️ Deploy en Google Cloud Run

### 1. Autenticar con gcloud
```bash
gcloud auth login
gcloud config set project TU_PROJECT_ID
```

### 2. Crear archivo de variables de entorno

Crea `.env.yaml`:
```yaml
GEMINI_API_KEY: "tu_gemini_api_key"
GROQ_API_KEY: "tu_groq_api_key"
TWILIO_ACCOUNT_SID: "tu_twilio_sid"
TWILIO_AUTH_TOKEN: "tu_twilio_token"
TWILIO_PHONE_NUMBER: "+1XXXXXXXXXX"
```

### 3. Desplegar
```bash
gcloud run deploy voice-agent-api \
  --source . \
  --region us-central1 \
  --platform managed \
  --allow-unauthenticated \
  --env-vars-file .env.yaml \
  --memory 1Gi \
  --timeout 300
```

### 4. Actualizar webhook en Twilio

Usa la URL que te proporciona Cloud Run (termina en `.run.app`)

## 📚 Estructura del Proyecto
```
voice-agent-poc/
├── src/
│   ├── agents/              # Lógica del agente de voz
│   │   └── voice_agent.py
│   ├── api/                 # Endpoints REST
│   │   ├── routes.py        # API de chat (testing)
│   │   └── twilio_routes.py # Webhooks de Twilio
│   ├── integrations/        # Integraciones externas
│   │   ├── gemini_client.py
│   │   ├── groq_client.py
│   │   ├── mock_crm.py
│   │   ├── appointment_storage.py
│   │   └── speech_service.py
│   ├── services/            # Servicios background
│   │   └── reminder_service.py
│   ├── utils/               # Utilidades
│   │   └── logger.py
│   └── main.py              # Aplicación FastAPI
├── config/                  # Configuración
│   └── settings.py
├── data/                    # Datos persistentes (JSON)
├── logs/                    # Logs de aplicación
├── tests/                   # Tests
├── .env                     # Variables de entorno (local)
├── .env.yaml               # Variables para Cloud Run
├── Dockerfile              # Configuración Docker
├── requirements.txt        # Dependencias Python
├── run.py                  # Script de inicio local
└── README.md
```

## 🧪 Testing

### Prueba de endpoints (sin voz)

Usa Swagger UI: `http://localhost:8000/docs`

**Ejemplo - Consultar horarios:**
```json
POST /api/v1/chat
{
  "message": "¿Cuáles son los horarios de atención?"
}
```

### Prueba de llamadas telefónicas

1. Asegúrate que el servidor esté corriendo
2. Asegúrate que el túnel esté activo
3. Llama al número de Twilio desde tu teléfono
4. Di: "Quiero agendar una cita para mañana en la tarde"

### Listar citas agendadas
```bash
cat data/appointments.json
```

## 📊 Logs y Monitoreo

### Logs de aplicación
```bash
tail -f logs/app.log
```

### Logs de llamadas (JSON estructurado)
```bash
tail -f logs/calls.jsonl
```

Cada línea es un evento JSON con:
- `timestamp`: Fecha/hora del evento
- `event`: Tipo (call_start, turn, call_end, error)
- `call_id`: ID único de la llamada
- `intent`: Intent detectado
- `confidence`: Nivel de confianza (0-1)
- `latency_ms`: Tiempo de respuesta

## 🔧 Configuración Avanzada

### Cambiar modelo de IA

Edita `config/settings.py`:
```python
llm_provider: str = "groq"  # "gemini" o "groq"
```

### Cambiar modelo de Groq

Edita `src/integrations/groq_client.py`:
```python
self.model = "llama-3.3-70b-versatile"  # o "llama-3.1-8b-instant"
```

### Modificar horarios de atención

Edita `config/settings.py`:
```python
business_hours: dict = {
    "lunes_viernes": "8:00 AM - 6:00 PM",
    "sabados": "9:00 AM - 1:00 PM",
    "domingos": "Cerrado"
}
```

### Programar recordatorios

Edita `src/services/reminder_service.py`:
```python
# Cambiar hora de revisión diaria
schedule.every().day.at("09:00").do(self.check_reminders)

# Para testing cada hora
schedule.every().hour.do(self.check_reminders)

# Para testing cada minuto
schedule.every(1).minutes.do(self.check_reminders)
```

## 🔐 Seguridad

- ⚠️ Nunca commitees `.env` o `.env.yaml` al repositorio
- ✅ Usa variables de entorno para todas las credenciales
- ✅ Rota las API keys periódicamente
- ✅ Usa HTTPS en producción (Cloud Run lo hace automáticamente)
- ✅ Los logs enmascaran PII (teléfonos, emails)

## 📈 Roadmap

### Fase 1 - PoC (Completado ✅)
- [x] Conversación básica con intents
- [x] Integración con Twilio
- [x] Sistema de recordatorios
- [x] Logs estructurados

### Fase 2 - Piloto (En progreso 🚧)
- [ ] Integración con CRM real
- [ ] Dashboard de analítica
- [ ] Fine-tuning con datos reales
- [ ] Tests con usuarios reales

### Fase 3 - Producción (Próximo 📋)
- [ ] Multi-tenant (varios clientes)
- [ ] Panel de administración
- [ ] Reportes automáticos
- [ ] Certificaciones de seguridad

## 🤝 Contribuir

1. Fork el proyecto
2. Crea tu feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push al branch (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📝 Licencia

[Especificar licencia - MIT, Apache 2.0, etc.]

## 👥 Equipo

Desarrollado por **VoxLab** - Pioneros en IA conversacional en Colombia

## 📞 Soporte

- Email: soporte@voxlab.co
- Issues: [GitHub Issues](link)
- Documentación: [Wiki](link)

## 🙏 Agradecimientos

- Groq por su increíble API gratuita
- Twilio por facilitar la telefonía programable
- Google Cloud por el tier gratuito generoso