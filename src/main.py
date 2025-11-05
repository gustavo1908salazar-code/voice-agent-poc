from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from src.services.reminder_service import reminder_service
from src.api.routes import router
from src.api.twilio_routes import router as twilio_router
from config.settings import settings


# Crear aplicación FastAPI
app = FastAPI(
    title="Voice Agent API",
    description="API para agente de voz con Gemini",
    version="1.0.0"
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


@app.get("/")
async def root():
    """Endpoint raíz"""
    return {
        "message": "Voice Agent API está funcionando",
        "docs": "/docs",
        "health": "/api/v1/health"
    }


@app.on_event("startup")
async def startup_event():
    """Evento al iniciar la aplicación"""
    print("=" * 50)
    print("🚀 Voice Agent API iniciando...")
    print(f"📝 Logs guardándose en: {settings.log_file}")
    print(f"🤖 Usando modelo: Gemini 1.5 Flash")
    print(f"🌐 Servidor: http://{settings.host}:{settings.port}")
    print(f"📚 Documentación: http://{settings.host}:{settings.port}/docs")
    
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