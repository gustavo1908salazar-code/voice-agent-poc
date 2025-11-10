from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uvicorn
from pathlib import Path
from src.services.reminder_service import reminder_service
from src.api.routes import router
from src.api.twilio_routes import router as twilio_router
from src.api.vertex_voice_routes import router as vertex_voice_router
from src.api.sales_routes import router as sales_router
from src.api.dashboard_routes import router as dashboard_router
from config.settings import settings


# Crear aplicación FastAPI
app = FastAPI(
    title="Voice Agent API",
    description="API para agente de voz con Gemini y Vertex AI",
    version="2.0.0"
)

# Configurar CORS (para permitir requests desde frontend)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción, especificar dominios
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Incluir rutas
app.include_router(router, prefix="/api/v1", tags=["chat"])
app.include_router(twilio_router, prefix="/api/v1", tags=["voice"])
app.include_router(vertex_voice_router, prefix="/api/v1", tags=["vertex-tts"])
app.include_router(sales_router, prefix="/api/v1", tags=["sales"])
app.include_router(dashboard_router, tags=["dashboard"])

# Montar archivos estáticos
static_path = Path(__file__).parent.parent / "static"
app.mount("/static", StaticFiles(directory=str(static_path)), name="static")


@app.get("/")
async def root():
    """Endpoint raíz"""
    return {
        "message": "Voice Agent API está funcionando",
        "docs": "/docs",
        "health": "/api/v1/health",
        "dashboard": "/api/v1/dashboard"
    }


@app.on_event("startup")
async def startup_event():
    """Evento al iniciar la aplicación"""
    print("=" * 50)
    print("🚀 Voice Agent API iniciando...")
    print(f"📝 Logs guardándose en: {settings.log_file}")
    print(f"🤖 LLM Provider: {settings.llm_provider.upper()}")
    if settings.llm_provider == "groq":
        print(f"🦙 Usando Groq (Llama 3.3 70B)")
    else:
        print(f"🔮 Usando Gemini 2.0 Flash")
    
    # Mostrar TTS configurado
    tts_names = {
        "openai": "OpenAI Nova",
        "vertex": f"Vertex AI {settings.vertex_tts_voice}"
    }
    tts_name = tts_names.get(settings.tts_provider, settings.tts_provider)
    print(f"🎤 TTS: {tts_name}")
    print(f"💬 Modo: Conversacional (estilo ChatGPT)")
    
    print(f"🌐 Servidor: http://{settings.host}:{settings.port}")
    print(f"📚 Documentación: http://{settings.host}:{settings.port}/docs")
    print(f"🎯 Dashboard Manager: http://{settings.host}:{settings.port}/api/v1/dashboard")
    print(f"🎙️  Test de voz: http://{settings.host}:{settings.port}/api/v1/tts/demo")
    
    # Iniciar servicio de recordatorios
    reminder_service.start()
    
    print("=" * 50)


@app.on_event("shutdown")
async def shutdown_event():
    """Evento al cerrar la aplicación"""
    reminder_service.stop()
    print("\n👋 Voice Agent API cerrando...")


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=True  # Auto-reload en desarrollo
    )