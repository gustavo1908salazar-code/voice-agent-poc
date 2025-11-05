from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Configuración general de la aplicación"""
    
    # API Keys
    gemini_api_key: str = Field(..., env="GEMINI_API_KEY")
    groq_api_key: str = Field(..., env="GROQ_API_KEY")

    # Configuración del agente
    agent_name: str = "Asistente Virtual"
    agent_language: str = "es"
    agent_temperature: float = 0.7
    llm_provider: str = "groq"  # "gemini" o "groq"


    # Twilio Configuration
    twilio_account_sid: str = Field(..., env="TWILIO_ACCOUNT_SID")
    twilio_auth_token: str = Field(..., env="TWILIO_AUTH_TOKEN")
    twilio_phone_number: str = Field(..., env="TWILIO_PHONE_NUMBER")  
      
    
    # Configuración del agente
    agent_name: str = "Asistente Virtual"
    agent_language: str = "es"
    agent_temperature: float = 0.7
    
    # Configuración de horarios del negocio
    business_hours: dict = {
        "lunes_viernes": "8:00 AM - 6:00 PM",
        "sabados": "9:00 AM - 1:00 PM",
        "domingos": "Cerrado"
    }
    
    # Configuración de logging
    log_level: str = "INFO"
    log_file: str = "logs/app.log"
    
    # Configuración del servidor
    host: str = "0.0.0.0"
    port: int = 8000
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Instancia global de configuración
settings = Settings()