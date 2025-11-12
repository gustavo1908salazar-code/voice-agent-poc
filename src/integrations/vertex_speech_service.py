from google.cloud import texttospeech
from google.cloud import speech
import os
from io import BytesIO
import base64
from config.settings import settings
from typing import Optional


class VertexSpeechService:
    """Google Cloud TTS/STT con voces Neural2"""
    
    def __init__(self):
        if hasattr(settings, 'google_application_credentials') and settings.google_application_credentials:
            os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = settings.google_application_credentials
        
        self.tts_client = texttospeech.TextToSpeechClient()
        self.stt_client = speech.SpeechClient()
        
        # Voz Neural2 (natural y amigable)
        self.voice = texttospeech.VoiceSelectionParams(
            language_code=settings.vertex_tts_language_code,
            name=settings.vertex_tts_voice,
            ssml_gender=texttospeech.SsmlVoiceGender.FEMALE
        )
        
        # Audio optimizado para telefonía con volumen aumentado
        self.audio_config = texttospeech.AudioConfig(
            audio_encoding=texttospeech.AudioEncoding.MP3,
            speaking_rate=0.98,
            pitch=1.5,
            volume_gain_db=8.0,  # Aumentado de 1.0 a 8.0 dB para más volumen
            effects_profile_id=['telephony-class-application'],
            sample_rate_hertz=24000
        )
    
    def text_to_speech(self, text: str, use_ssml: bool = False) -> bytes:
        """Convierte texto a voz con Neural2"""
        try:
            if use_ssml:
                synthesis_input = texttospeech.SynthesisInput(ssml=text)
            else:
                ssml_text = f'<speak>{text}</speak>'
                synthesis_input = texttospeech.SynthesisInput(ssml=ssml_text)
            
            # Realizar la síntesis
            response = self.tts_client.synthesize_speech(
                input=synthesis_input,
                voice=self.voice,
                audio_config=self.audio_config
            )
            
            return response.audio_content
            
        except Exception as e:
            print(f"❌ Error en TTS: {e}")
            # Si hay error, usar voz de respaldo más simple pero igual Neural
            try:
                fallback_voice = texttospeech.VoiceSelectionParams(
                    language_code="es-ES",
                    name="es-ES-Neural2-A"
                )
                response = self.tts_client.synthesize_speech(
                    input=texttospeech.SynthesisInput(text="Lo siento, hubo un error técnico."),
                    voice=fallback_voice,
                    audio_config=self.audio_config
                )
                return response.audio_content
            except:
                standard_voice = texttospeech.VoiceSelectionParams(
                    language_code="es-ES",
                    name="es-ES-Standard-A"
                )
                basic_config = texttospeech.AudioConfig(
                    audio_encoding=texttospeech.AudioEncoding.MP3
                )
                response = self.tts_client.synthesize_speech(
                    input=texttospeech.SynthesisInput(text="Lo siento, hubo un error."),
                    voice=standard_voice,
                    audio_config=basic_config
                )
                return response.audio_content
    
    def text_to_speech_with_context(self, text: str, intent: str = "neutral", confidence: float = 1.0) -> bytes:
        """TTS con emoción basada en el intent detectado"""
        emotion_config = self._get_emotion_for_intent(intent, confidence)
        ssml = self._create_expressive_ssml(text, emotion_config)
        return self.text_to_speech(ssml, use_ssml=True)
    
    def _get_emotion_for_intent(self, intent: str, confidence: float) -> dict:
        """Mapea intents a configuraciones de prosody"""
        emotion_map = {
            "agendar_cita": {
                "rate": "100%",
                "pitch": "+1st",
                "volume": "+3dB",  # Aumentado
                "emphasis": "moderate"
            },
            "cancelar_cita": {
                "rate": "95%",
                "pitch": "0st",
                "volume": "+2dB",  # Aumentado
                "emphasis": "moderate"
            },
            "consultar_horario": {
                "rate": "100%",
                "pitch": "+0.5st",
                "volume": "+2dB",  # Aumentado
                "emphasis": "moderate"
            },
            "consultar_pedido": {
                "rate": "100%",
                "pitch": "+0.5st",
                "volume": "+2dB",  # Aumentado
                "emphasis": "moderate"
            },
            "transferir_humano": {
                "rate": "95%",
                "pitch": "0st",
                "volume": "+2dB",  # Aumentado
                "emphasis": "reduced"
            },
            "error": {
                "rate": "92%",
                "pitch": "-0.5st",
                "volume": "+2dB",  # Aumentado
                "emphasis": "moderate"
            },
            "neutral": {
                "rate": "100%",
                "pitch": "+0.5st",
                "volume": "+2dB",  # Aumentado
                "emphasis": "moderate"
            }
        }
        
        config = emotion_map.get(intent, emotion_map["neutral"])
        
        if confidence < 0.7:
            config["rate"] = "95%"
            config["emphasis"] = "reduced"
        
        return config
    
    def _create_expressive_ssml(self, text: str, emotion_config: dict) -> str:
        """Genera SSML con prosody y pausas naturales"""
        sentences = text.split('. ')
        ssml_parts = ['<speak>']
        
        for i, sentence in enumerate(sentences):
            if not sentence.strip():
                continue
            
            if not sentence.endswith('.') and not sentence.endswith('?') and not sentence.endswith('!'):
                sentence += '.'
            
            emphasized_sentence = self._add_emphasis_to_keywords(sentence, emotion_config["emphasis"])
            
            ssml_parts.append(f'''
                <prosody rate="{emotion_config["rate"]}" 
                         pitch="{emotion_config["pitch"]}" 
                         volume="{emotion_config["volume"]}">
                    {emphasized_sentence}
                </prosody>
            ''')
            
            if i < len(sentences) - 1:
                ssml_parts.append('<break time="250ms"/>')
        
        ssml_parts.append('</speak>')
        return ''.join(ssml_parts)
    
    def _add_emphasis_to_keywords(self, text: str, emphasis_level: str) -> str:
        """Enfatiza palabras clave importantes"""
        keywords = [
            'hola', 'gracias', 'perfecto', 'excelente', 'listo', 'claro',
            'confirmado', 'agendada', 'cita', 'pedido', 'ayudarte',
            'bienvenido', 'sí', 'no', 'importante', 'recordatorio'
        ]
        
        words = text.split()
        emphasized_words = []
        
        for word in words:
            word_lower = word.lower().strip('.,!?¿¡')
            if word_lower in keywords:
                emphasized_words.append(f'<emphasis level="{emphasis_level}">{word}</emphasis>')
            else:
                emphasized_words.append(word)
        
        return ' '.join(emphasized_words)
    
    def text_to_speech_data_url(self, text: str) -> str:
        """Convierte texto a data URL base64 para Twilio"""
        audio_bytes = self.text_to_speech(text)
        base64_audio = base64.b64encode(audio_bytes).decode('utf-8')
        return f"data:audio/mp3;base64,{base64_audio}"
    
    def create_ssml_with_emotion(self, text: str, emotion: str = "neutral") -> str:
        """Crea SSML con prosodia según emoción"""
        emotions_config = {
            "happy": {"rate": "105%", "pitch": "+2st"},
            "excited": {"rate": "110%", "pitch": "+3st"},
            "calm": {"rate": "95%", "pitch": "-1st"},
            "sad": {"rate": "90%", "pitch": "-2st"},
            "neutral": {"rate": "100%", "pitch": "+0st"}
        }
        
        config = emotions_config.get(emotion, emotions_config["neutral"])
        
        ssml = f'''<speak>
            <prosody rate="{config["rate"]}" pitch="{config["pitch"]}">
                {text}
            </prosody>
        </speak>'''
        
        return ssml
    
    def speech_to_text(self, audio_content: bytes, language_code: str = "es-CO") -> str:
        """Convierte audio a texto con Cloud Speech-to-Text"""
        try:
            audio = speech.RecognitionAudio(content=audio_content)
            
            config = speech.RecognitionConfig(
                encoding=speech.RecognitionConfig.AudioEncoding.MULAW,
                sample_rate_hertz=8000,
                language_code=language_code,
                alternative_language_codes=["es-ES", "es-MX"],
                enable_automatic_punctuation=True,
                enable_spoken_punctuation=False,
                enable_spoken_emojis=False,
                model="phone_call",
                use_enhanced=True,
                profanity_filter=False,
                speech_contexts=[
                    speech.SpeechContext(
                        phrases=[
                            "cita", "pedido", "horario", "agendar", "cancelar",
                            "contraseña", "restablecer", "consultar", "teléfono",
                            "correo", "email", "mañana", "tarde", "número"
                        ],
                        boost=10.0
                    )
                ]
            )
            
            response = self.stt_client.recognize(config=config, audio=audio)
            
            full_text = ""
            for result in response.results:
                full_text += result.alternatives[0].transcript + " "
            
            transcribed = full_text.strip()
            print(f"🎤 Transcripción: {transcribed}")
            return transcribed
            
        except Exception as e:
            print(f"❌ Error en STT: {e}")
            import traceback
            print(traceback.format_exc())
            return ""
    
    def get_available_voices(self, language_code: str = "es-ES") -> list:
        """Lista voces disponibles para un idioma"""
        try:
            response = self.tts_client.list_voices(language_code=language_code)
            voices = []
            for voice in response.voices:
                voices.append({
                    "name": voice.name,
                    "gender": texttospeech.SsmlVoiceGender(voice.ssml_gender).name,
                    "language_codes": voice.language_codes
                })
            return voices
        except Exception as e:
            print(f"Error listando voces: {e}")
            return []


# Instancia global (lazy initialization)
vertex_speech_service = None
if settings.google_cloud_project:
    try:
        vertex_speech_service = VertexSpeechService()
    except Exception as e:
        print(f"⚠️  No se pudo inicializar Vertex speech service: {e}")
        vertex_speech_service = None