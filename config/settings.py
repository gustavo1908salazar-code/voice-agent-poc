from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Configuración de la aplicación"""
    
    # Google Cloud & Gemini
    gemini_api_key: str = Field(..., env="GEMINI_API_KEY")
    google_cloud_project: str = Field(..., env="GOOGLE_CLOUD_PROJECT")
    google_application_credentials: str = Field(default="", env="GOOGLE_APPLICATION_CREDENTIALS")
    
    # Groq (opcional)
    groq_api_key: str = Field(default="", env="GROQ_API_KEY")
    
    # OpenAI
    openai_api_key: str = Field(default="", env="OPENAI_API_KEY")
    
    # Vertex AI
    vertex_location: str = Field(default="us-central1", env="VERTEX_LOCATION")
    vertex_model_name: str = Field(default="gemini-pro", env="VERTEX_MODEL_NAME")
    
    # Vertex AI TTS
    vertex_tts_voice: str = Field(default="es-ES-Neural2-C", env="VERTEX_TTS_VOICE")
    vertex_tts_language_code: str = Field(default="es-ES", env="VERTEX_TTS_LANGUAGE_CODE")
    vertex_tts_speaking_rate: float = Field(default=0.98, env="VERTEX_TTS_SPEAKING_RATE")
    vertex_tts_pitch: float = Field(default=1.5, env="VERTEX_TTS_PITCH")
    
    # OpenAI TTS (Nova - Default)
    openai_tts_voice: str = Field(default="nova", env="OPENAI_TTS_VOICE")
    openai_tts_model: str = Field(default="tts-1-hd", env="OPENAI_TTS_MODEL")
    openai_tts_speed: float = Field(default=0.95, env="OPENAI_TTS_SPEED")
    
    # TTS Provider (openai/vertex)
    tts_provider: str = Field(default="vertex", env="TTS_PROVIDER")
    
    # Configuración del agente conversacional
    agent_name: str = "Sofia"  # Nombre del asistente virtual
    agent_language: str = "es-CO"  # Español colombiano
    agent_temperature: float = 0.7  # Control de creatividad en respuestas
    
    # Estrategia de modelo LLM híbrido
    llm_provider: str = "groq"  # Proveedor principal (groq/gemini)
    llm_fallback: str = "gemini"  # Respaldo en caso de falla
    use_gemini_for_complex: bool = True  # Usar Gemini para casos complejos

    # Twilio
    twilio_account_sid: str = Field(..., env="TWILIO_ACCOUNT_SID")
    twilio_auth_token: str = Field(..., env="TWILIO_AUTH_TOKEN")
    twilio_phone_number: str = Field(..., env="TWILIO_PHONE_NUMBER")  
    
    # Horarios
    business_hours: dict = {
        "lunes_viernes": "8:00 AM - 6:00 PM",
        "sabados": "9:00 AM - 1:00 PM",
        "domingos": "Cerrado"
    }
    
    # Logging
    log_level: str = "INFO"
    log_file: str = "logs/app.log"
    
    # Servidor
    host: str = "0.0.0.0"
    port: int = 8000
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()