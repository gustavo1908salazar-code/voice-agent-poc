from fastapi import APIRouter, HTTPException
from fastapi.responses import Response, StreamingResponse
from pydantic import BaseModel
from typing import Optional
import io

from src.integrations.vertex_speech_service import vertex_speech_service


router = APIRouter()


class TTSRequest(BaseModel):
    """Modelo para requests de Text-to-Speech"""
    text: str
    voice: Optional[str] = None
    language_code: Optional[str] = None
    speaking_rate: Optional[float] = None
    pitch: Optional[float] = None
    use_ssml: bool = False


class VoiceListResponse(BaseModel):
    """Modelo para listar voces disponibles"""
    name: str
    gender: str
    language_codes: list


@router.post("/tts/synthesize")
async def synthesize_speech(request: TTSRequest):
    """
    Convierte texto a voz usando Vertex AI TTS
    
    Args:
        request: TTSRequest con el texto y configuración de voz
        
    Returns:
        Audio MP3
    """
    try:
        # Generar audio
        audio_bytes = vertex_speech_service.text_to_speech(
            text=request.text,
            use_ssml=request.use_ssml
        )
        
        # Retornar como respuesta de audio
        return Response(
            content=audio_bytes,
            media_type="audio/mpeg",
            headers={
                "Content-Disposition": "inline; filename=speech.mp3"
            }
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/tts/synthesize-base64")
async def synthesize_speech_base64(request: TTSRequest):
    """
    Convierte texto a voz y retorna en base64 (útil para APIs)
    
    Args:
        request: TTSRequest con el texto y configuración de voz
        
    Returns:
        JSON con audio en base64
    """
    try:
        # Generar audio
        audio_bytes = vertex_speech_service.text_to_speech(
            text=request.text,
            use_ssml=request.use_ssml
        )
        
        # Convertir a base64
        import base64
        audio_base64 = base64.b64encode(audio_bytes).decode('utf-8')
        
        return {
            "audio_base64": audio_base64,
            "content_type": "audio/mpeg",
            "text": request.text
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/tts/voices")
async def list_available_voices(language_code: str = "es-ES"):
    """
    Lista todas las voces disponibles para un idioma
    
    Args:
        language_code: Código del idioma (default: es-ES)
        
    Returns:
        Lista de voces disponibles
    """
    try:
        voices = vertex_speech_service.get_available_voices(language_code)
        return {
            "language_code": language_code,
            "total_voices": len(voices),
            "voices": voices
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/tts/test-emotions")
async def test_emotional_speech(text: str, emotion: str = "neutral"):
    """
    Prueba diferentes emociones en la síntesis de voz
    
    Args:
        text: Texto a sintetizar
        emotion: happy, sad, excited, calm, neutral
        
    Returns:
        Audio con emoción aplicada
    """
    try:
        # Crear SSML con emoción
        ssml = vertex_speech_service.create_ssml_with_emotion(text, emotion)
        
        # Generar audio
        audio_bytes = vertex_speech_service.text_to_speech(ssml, use_ssml=True)
        
        return Response(
            content=audio_bytes,
            media_type="audio/mpeg",
            headers={
                "Content-Disposition": f"inline; filename=speech_{emotion}.mp3"
            }
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/tts/demo")
async def demo_voice():
    """
    Demo rápido de la voz configurada
    
    Returns:
        Audio de demostración
    """
    try:
        demo_text = (
            "¡Hola! Soy tu asistente virtual. "
            "Estoy aquí para ayudarte con lo que necesites. "
            "Mi voz ahora es más natural y amigable gracias a la tecnología de Google Cloud."
        )
        
        audio_bytes = vertex_speech_service.text_to_speech(demo_text)
        
        return Response(
            content=audio_bytes,
            media_type="audio/mpeg",
            headers={
                "Content-Disposition": "inline; filename=demo.mp3"
            }
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
