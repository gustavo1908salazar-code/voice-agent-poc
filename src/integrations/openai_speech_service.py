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
        self.default_speed = 0.85  # Más pausado para mejor comprensión (antes 0.90)
        self.volume_boost_db = 12  # Aumentar volumen en 12 dB
    
    def text_to_speech(self, text: str, speed: float = None) -> bytes:
        """
        Convierte texto a voz usando OpenAI TTS
        
        Args:
            text: Texto a sintetizar
            speed: Velocidad (0.25 - 4.0). Default: 0.85
        
        Returns:
            Audio en formato MP3 (bytes)
        """
        try:
            # Normalizar texto para mejor pronunciación en español
            normalized_text = self._normalize_for_spanish(text)
            
            response = self.client.audio.speech.create(
                model=self.model,
                voice=self.voice,
                input=normalized_text,
                speed=speed or self.default_speed
            )
            
            # Aumentar volumen del audio
            audio_data = response.content
            return self._increase_volume(audio_data)
            
        except Exception as e:
            print(f"❌ Error en OpenAI TTS: {e}")
            raise
    
    def _normalize_for_spanish(self, text: str) -> str:
        """
        Normaliza el texto para mejorar la pronunciación en español
        Convierte símbolos y números a palabras en español
        """
        import re
        
        # Convertir símbolos comunes
        text = text.replace('%', ' por ciento ')
        text = text.replace('$', ' pesos ')
        text = text.replace('USD', ' dólares ')
        text = text.replace('COP', ' pesos colombianos ')
        
        # Separar números con puntos de miles para mejor pronunciación
        # Ej: "299.000" -> "doscientos noventa y nueve mil"
        # Por ahora solo reemplazamos el formato para que lea más natural
        text = re.sub(r'(\d{1,3})\.(\d{3})', r'\1 mil \2', text)
        
        # Mejorar pronunciación de palabras técnicas en inglés
        text = text.replace('Python', 'Paizon')  # Pronunciación fonética
        text = text.replace('CRM', 'ce erre eme')
        
        return text
    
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
        """Ajusta velocidad según el intent para dar más naturalidad y claridad"""
        speed_map = {
            "agendar_cita": 0.85,          # Claro y pausado
            "cancelar_cita": 0.82,         # Más lento, empático
            "consultar_horario": 0.85,     # Claro
            "consultar_pedido": 0.83,      # Muy claro
            "transferir_humano": 0.82,     # Lento, empático
            "error": 0.80,                 # Muy lento
            "bienvenida": 0.87,            # Un poco más energético
            "despedida": 0.85,             # Cálido y pausado
            "neutral": 0.85,               # Default más pausado
            "opening": 0.85,               # Ventas: claro desde el inicio
            "presentation": 0.83,          # Ventas: muy claro al presentar producto
            "objection_handling": 0.82,    # Ventas: pausado y empático
            "closing": 0.85                # Ventas: claro y confiado
        }
        
        speed = speed_map.get(intent, 0.85)
        
        # Si la confianza es baja, hablar un poco más lento
        if confidence < 0.7:
            speed *= 0.95
        
        return speed


# Instancia global (lazy initialization)
openai_speech_service = None
if os.getenv("OPENAI_API_KEY"):
    try:
        openai_speech_service = OpenAISpeechService()
    except Exception as e:
        print(f"⚠️  No se pudo inicializar OpenAI speech service: {e}")
        openai_speech_service = None
