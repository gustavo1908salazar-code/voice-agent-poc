from fastapi import APIRouter, Form, Response, Request
from twilio.twiml.voice_response import VoiceResponse, Gather
from typing import Optional
import uuid

from src.agents.voice_agent import VoiceAgent
from src.integrations.vertex_speech_service import vertex_speech_service


router = APIRouter()

call_sessions = {}
audio_cache = {}  # {audio_id: {"text": str, "intent": str, "confidence": float}}


@router.post("/voice/incoming")
async def handle_incoming_call(
    request: Request,
    CallSid: str = Form(...),
    From: str = Form(...),
    To: str = Form(...)
):
    """Webhook para llamadas entrantes con Vertex AI TTS"""
    print(f"📞 Nueva llamada: {CallSid} desde {From}")
    
    call_sessions[CallSid] = VoiceAgent(call_id=CallSid, phone_number=From)
    response = VoiceResponse()
    
    welcome_message = (
        "¡Hola! Soy tu asistente virtual. "
        "Puedo ayudarte con horarios, consultar el estado de tus pedidos "
        "y agendar o cancelar citas. "
        "¿En qué puedo ayudarte hoy?"
    )
    
    audio_id = str(uuid.uuid4())
    audio_cache[audio_id] = {
        "text": welcome_message,
        "intent": "bienvenida",
        "confidence": 1.0
    }
    
    base_url = str(request.base_url).rstrip('/')
    audio_url = f"{base_url}/api/v1/voice/audio/{audio_id}"
    response.play(audio_url)
    
    gather = Gather(
        input='speech',
        action='/api/v1/voice/process',
        method='POST',
        language='es-CO',
        speech_timeout='auto',
        timeout=5,
        hints='cita, pedido, horario, agendar, cancelar, contraseña'
    )
    
    response.append(gather)
    return Response(content=str(response), media_type="application/xml")


@router.post("/voice/process")
async def process_speech(
    request: Request,
    CallSid: str = Form(...),
    RecordingUrl: Optional[str] = Form(None),
    SpeechResult: Optional[str] = Form(None)
):
    """
    Procesa la respuesta del usuario (voz transcrita por Twilio)
    Responde con voz neural de Vertex AI
    """
    print(f"🎤 Procesando respuesta de llamada: {CallSid}")
    
    # Obtener el texto del usuario
    user_input = SpeechResult or "No entendí"
    print(f"👤 Usuario dijo: {user_input}")
    
    if CallSid not in call_sessions:
        call_sessions[CallSid] = VoiceAgent(call_id=CallSid, phone_number="unknown")
    
    agent = call_sessions[CallSid]
    result = agent.process_user_input(user_input)
    
    print(f"🤖 Respuesta: {result['response']}")
    print(f"🎯 Intent: {result['intent']} (conf: {result['confidence']})")
    
    response = VoiceResponse()
    base_url = str(request.base_url).rstrip('/')
    
    audio_id = str(uuid.uuid4())
    audio_cache[audio_id] = {
        "text": result["response"],
        "intent": result["intent"],
        "confidence": result["confidence"]
    }
    audio_url = f"{base_url}/api/v1/voice/audio/{audio_id}"
    response.play(audio_url)
    
    if result["should_transfer"]:
        transfer_audio_id = str(uuid.uuid4())
        audio_cache[transfer_audio_id] = {
            "text": "Te estoy transfiriendo con un asesor.",
            "intent": "transferir_humano",
            "confidence": 1.0
        }
        response.play(f"{base_url}/api/v1/voice/audio/{transfer_audio_id}")
        response.hangup()
        agent.end_call(transferred=True)
        del call_sessions[CallSid]
        
    elif result["should_end"]:
        goodbye_audio_id = str(uuid.uuid4())
        audio_cache[goodbye_audio_id] = {
            "text": "Gracias por comunicarte. ¡Que tengas un excelente día!",
            "intent": "despedida",
            "confidence": 1.0
        }
        response.play(f"{base_url}/api/v1/voice/audio/{goodbye_audio_id}")
        response.hangup()
        agent.end_call(transferred=False)
        del call_sessions[CallSid]
        
    else:
        gather = Gather(
            input='speech',
            action='/api/v1/voice/process',
            method='POST',
            language='es-CO',  # Español colombiano
            speech_timeout='auto',
            timeout=5,
            hints='cita, pedido, horario, agendar, cancelar, contraseña, sí, no, mañana, tarde'
        )
        response.append(gather)
    
    return Response(content=str(response), media_type="application/xml")


@router.get("/voice/audio/{audio_id}")
async def serve_audio(audio_id: str):
    """Sirve audio generado con Vertex AI TTS con emoción"""
    if audio_id not in audio_cache:
        return Response(content="Audio not found", status_code=404)
    
    audio_data = audio_cache[audio_id]
    text = audio_data["text"]
    intent = audio_data.get("intent")
    confidence = audio_data.get("confidence", 0.0)
    
    try:
        audio_bytes = vertex_speech_service.text_to_speech_with_context(text, intent, confidence)
        del audio_cache[audio_id]
        
        return Response(
            content=audio_bytes,
            media_type="audio/mpeg",
            headers={
                "Content-Disposition": "inline",
                "Cache-Control": "no-cache"
            }
        )
        
    except Exception as e:
        print(f"❌ Error generando audio: {e}")
        return Response(content="Error generating audio", status_code=500)


@router.post("/voice/reminder")
async def reminder_call(
    CallSid: str = Form(...),
    cita_id: str = Form(...),
    fecha: str = Form(...),
    horario: str = Form(...)
):
    """Webhook para recordatorios salientes"""
    print(f"📞 Recordatorio: {CallSid} para cita {cita_id}")
    
    response = VoiceResponse()
    
    mensaje = (f"Hola, te llamamos para recordarte que tienes una cita "
              f"el {fecha} en la {horario}. "
              f"Tu número de confirmación es {cita_id}. "
              f"Si necesitas cancelar o reprogramar, puedes llamarnos. "
              f"Gracias y que tengas un buen día.")
    
    response.say(
        mensaje,
        voice='Polly.Mia',
        language='es-MX'
    )
    
    response.hangup()
    
    return Response(content=str(response), media_type="application/xml")


@router.post("/voice/status")
async def call_status(
    CallSid: str = Form(...),
    CallStatus: str = Form(...)
):
    """
    Webhook para recibir actualizaciones de estado de la llamada
    """
    print(f"📊 Estado de llamada {CallSid}: {CallStatus}")
    
    if CallStatus in ['completed', 'failed', 'busy', 'no-answer']:
        # Limpiar sesión si existe
        if CallSid in call_sessions:
            agent = call_sessions[CallSid]
            agent.end_call(transferred=False)
            del call_sessions[CallSid]
    
    return {"status": "ok"}