"""
Servicio de Text-to-Speech usando OpenAI
Voz Nova - La más natural para español
"""

from openai import OpenAI
import os
from typing import Optional
from pydub import AudioSegment
from io import BytesIO


class OpenAISpeechService:
    """OpenAI TTS con voz Nova"""
    
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.voice = "nova"  # Voz femenina, cálida y natural
        self.model = "tts-1-hd"  # Alta calidad (más natural y humana)
        self.default_speed = 0.90  # Más lento para mejor claridad (antes 0.95)
        self.volume_boost_db = 9  # Aumentar volumen en 9 dB (ajustable)
    
    def text_to_speech(self, text: str, speed: float = None) -> bytes:
        """
        Convierte texto a voz usando OpenAI TTS
        
        Args:
            text: Texto a sintetizar
            speed: Velocidad (0.25 - 4.0). Default: 0.95
        
        Returns:
            Audio en formato MP3 (bytes)
        """
        try:
            response = self.client.audio.speech.create(
                model=self.model,
                voice=self.voice,
                input=text,
                speed=speed or self.default_speed
            )
            
            # Aumentar volumen del audio
            audio_data = response.content
            return self._increase_volume(audio_data)
            
        except Exception as e:
            print(f"❌ Error en OpenAI TTS: {e}")
            raise
    
    def _increase_volume(self, audio_bytes: bytes) -> bytes:
        """
        Aumenta el volumen del audio usando pydub (optimizado para calidad)
        
        Args:
            audio_bytes: Audio original en MP3
        
        Returns:
            Audio con volumen aumentado en MP3
        """
        try:
            # Cargar audio desde bytes
            audio = AudioSegment.from_mp3(BytesIO(audio_bytes))
            
            # Aumentar volumen
            louder_audio = audio + self.volume_boost_db
            
            # Exportar manteniendo alta calidad
            output = BytesIO()
            louder_audio.export(
                output, 
                format="mp3",
                bitrate="128k",  # Bitrate alto para mantener calidad
                parameters=["-q:a", "2"]  # Alta calidad (0 es la mejor, 2 es muy buena)
            )
            
            return output.getvalue()
            
        except Exception as e:
            print(f"⚠️ Error al aumentar volumen (usando audio original): {e}")
            return audio_bytes  # Devolver audio original si falla
    
    def text_to_speech_with_context(self, text: str, intent: str = "neutral", 
                                    confidence: float = 1.0) -> bytes:
        """
        TTS con ajuste de velocidad según el intent
        
        Args:
            text: Texto a sintetizar
            intent: Intent detectado (para ajustar velocidad)
            confidence: Confianza del intent
        
        Returns:
            Audio en formato MP3 (bytes)
        """
        # Ajustar velocidad según el contexto
        speed = self._get_speed_for_intent(intent, confidence)
        
        return self.text_to_speech(text, speed)
    
    def _get_speed_for_intent(self, intent: str, confidence: float) -> float:
        """Ajusta velocidad según el intent para dar más naturalidad"""
        speed_map = {
            "agendar_cita": 0.92,          # Claro y pausado
            "cancelar_cita": 0.88,         # Más lento, empático
            "consultar_horario": 0.92,     # Claro
            "consultar_pedido": 0.90,      # Muy claro
            "transferir_humano": 0.88,     # Lento, empático
            "error": 0.85,                 # Muy lento
            "bienvenida": 0.95,            # Poco más energético pero no rápido
            "despedida": 0.90,             # Cálido y pausado
            "neutral": 0.90                # Default más lento
        }
        
        speed = speed_map.get(intent, 0.90)
        
        # Si la confianza es baja, hablar un poco más lento
        if confidence < 0.7:
            speed *= 0.95
        
        return speed


# Instancia global
openai_speech_service = OpenAISpeechService()
