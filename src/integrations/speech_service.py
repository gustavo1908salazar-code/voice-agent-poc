from gtts import gTTS
from io import BytesIO
import base64


class SpeechService:
    """Servicio para conversión de texto a voz"""
    
    @staticmethod
    def text_to_speech(text: str, lang: str = "es", accent: str = "com.co") -> bytes:
        """
        Convierte texto a audio usando gTTS
        
        Args:
            text: Texto a convertir
            lang: Idioma (es para español)
            accent: Acento regional (com.co para Colombia)
            
        Returns:
            Audio en bytes (formato MP3)
        """
        try:
            tts = gTTS(text=text, lang=lang, tld=accent, slow=False)
            audio_buffer = BytesIO()
            tts.write_to_fp(audio_buffer)
            audio_buffer.seek(0)
            return audio_buffer.read()
        except Exception as e:
            print(f"Error en TTS: {e}")
            # Audio de fallback
            tts = gTTS(text="Lo siento, hubo un error.", lang=lang)
            audio_buffer = BytesIO()
            tts.write_to_fp(audio_buffer)
            audio_buffer.seek(0)
            return audio_buffer.read()
    
    @staticmethod
    def audio_to_base64(audio_bytes: bytes) -> str:
        """Convierte audio bytes a base64 para Twilio"""
        return base64.b64encode(audio_bytes).decode('utf-8')


# Instancia global
speech_service = SpeechService()